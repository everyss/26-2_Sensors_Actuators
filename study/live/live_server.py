"""실시간 필터 비교 3D 보기 (브라우저).

  실시간 (Movella DOT, Python 3.10 + SDK 환경):
    ..\\GAIT_PHASE_DETECTION\\dataset\\.venv_dot\\Scripts\\python live\\live_server.py --roles R_THI R_SHK R_FT
  녹화 다시 재생 (SDK 필요 없음, 아무 파이썬):
    python live\\live_server.py --replay <CSV 폴더> [--cond WALK] [--speed 1] [--loop]

  → 브라우저에서 http://localhost:8765  (필터마다 한 칸, 같은 카메라. 마우스로 돌려 옆에서 보기)

  시작하면 1 s 동안 가만히 (초기 자세 · 자이로 편향) → 자동으로 '선 자세 = 0' 보정.
  화면 버튼: [필터 다시 시작] 가만히 서서 누름 · [자세 보정] 선 자세에서 누름.
  실시간 모드는 받은 원자료를 data/live_logs/ 에 CSV 로 남긴다 (run_compare.py 로 그대로 분석 가능).

센서 안 녹화 (dot_session.py) 와 실시간 전송은 동시에 못 한다. 실시간은 데모 · 영상용,
논문 자료는 120 Hz 센서 안 녹화로.
"""
import argparse
import json
import math
import os
import queue
import sys
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from imufilt import io_dot  # noqa: E402
from imufilt.engine import STILL_DPS  # noqa: E402
from imufilt.filters import ORDER, initial_state, make_bank  # noqa: E402
from imufilt.quat import a_rotvec, qconj, qmul, rot_t  # noqa: E402

ROLES = io_dot.ROLES
JOINTS = io_dot.JOINTS


def quat_angle(a, b):
    d = abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3])
    return 2 * math.acos(min(1.0, d))


def tilt_err_deg(q, r):
    u, v = rot_t(q, (0, 0, 1)), rot_t(r, (0, 0, 1))
    c = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))
    return math.degrees(math.acos(c))


class RolePipe:
    """센서 하나: 초기화 (init_s 정지) → 모든 필터 실행."""

    def __init__(self, role, names, params, init_s):
        self.role, self.names, self.params, self.init_s = role, names, params, init_s
        self.reset()

    def reset(self):
        self.state = "init"
        self.buf = []
        self.last_st = None
        self.dts = []
        self.bank = make_bank(self.names, self.params)
        self.q = {}
        self.err = {}
        self.bias = (0.0, 0.0, 0.0)
        self.n = 0

    def feed(self, st, acc, gyr, mag, qref):
        dt = None
        if self.last_st is not None:
            d = st - self.last_st
            if d < 0:
                d += 2 ** 32
            dt = min(max(d / 1e6, 1e-4), 0.1)
            self.dts.append(dt)
        self.last_st = st
        if qref is not None:
            self.q["REF"] = qref
        if self.state == "init":
            self.buf.append((acc, gyr, mag))
            fs = 1.0 / np.median(self.dts) if len(self.dts) > 5 else None
            if fs and len(self.buf) >= self.init_s * fs:
                A = np.array([b[0] for b in self.buf])
                Gy = np.array([b[1] for b in self.buf])
                M = np.array([b[2] for b in self.buf]) if all(b[2] is not None for b in self.buf) else None
                q0, m_ref = initial_state(A, M)
                if np.degrees(np.median(np.linalg.norm(Gy, axis=1))) < STILL_DPS:
                    self.bias = tuple(Gy.mean(0))
                for f in self.bank:
                    f.reset(q0, m_ref)
                    self.q[f.name] = q0
                self.state = "run"
            return
        g = (gyr[0] - self.bias[0], gyr[1] - self.bias[1], gyr[2] - self.bias[2])
        self.n += 1
        for f in self.bank:
            if f.uses_mag and mag is None:
                continue
            q = f.update(dt, acc, g, mag)
            self.q[f.name] = q
            if qref is not None:
                e = tilt_err_deg(q, qref)
                self.err[f.name] = e if f.name not in self.err else 0.98 * self.err[f.name] + 0.02 * e


class Pipeline:
    def __init__(self, roles, names, params, init_s, gyro_units="auto", log_dir=None, tag="LIVE"):
        self.lock = threading.Lock()
        self.names = names
        self.roles = roles
        self.pipes = {r: RolePipe(r, names, params, init_s) for r in roles}
        self.qcal = {}
        self.need_cal = True
        self.units = "deg" if gyro_units == "auto" else gyro_units
        self.auto_units = gyro_units == "auto"
        self._u_ref = self._u_raw = 0.0
        self._last_ref = {}
        self.axis = {}
        self.hist = {j: [] for j in JOINTS}
        self._axis_t = 0.0
        self.src = ""
        self.log_dir, self.tag = log_dir, tag
        self.logs = {}
        self.t_start = time.time()
        self.n_in = 0

    # ---------- 입력 ----------
    def feed(self, role, st, acc, gyr_raw, mag, qref):
        with self.lock:
            self.n_in += 1
            if self.auto_units and qref is not None:
                self._check_units(role, st, gyr_raw, qref)
            k = math.pi / 180 if self.units == "deg" else 1.0
            gyr = (gyr_raw[0] * k, gyr_raw[1] * k, gyr_raw[2] * k)
            p = self.pipes[role]
            was = p.state
            p.feed(st, acc, gyr, mag, qref)
            if was == "init" and p.state == "run":
                print(f"[{role}] 초기화 끝 (자이로 편향 {np.degrees(p.bias).round(2).tolist()} °/s)")
            if self.need_cal and all(pp.state == "run" for pp in self.pipes.values()):
                self._calibrate()
            if self.log_dir:
                self._log(role, st, acc, gyr_raw, mag, qref, k)

    def _check_units(self, role, st, gyr_raw, qref):
        last = self._last_ref.get(role)
        self._last_ref[role] = (st, qref)
        if last is None:
            return
        d = st - last[0]
        if d < 0:
            d += 2 ** 32
        dt = d / 1e6
        if not (0 < dt < 0.1):
            return
        n = math.sqrt(sum(v * v for v in gyr_raw))
        a = quat_angle(last[1], qref)
        if a < math.radians(0.05):
            return
        self._u_ref += a
        self._u_raw += n * dt
        if self._u_ref > 3.0:
            ratio = self._u_ref / max(self._u_raw, 1e-9)
            units = "rad" if ratio > 0.3 else "deg"
            self.auto_units = False
            print(f"자이로 단위 자동 판정: {units} (기준 회전 / 자이로 적분 = {ratio:.3f})")
            if units != self.units:
                self.units = units
                for pp in self.pipes.values():
                    pp.reset()
                self.need_cal = True
                print("  단위가 달라서 필터를 다시 시작 (1 s 가만히)")

    def _log(self, role, st, acc, gyr_raw, mag, qref, k):
        f = self.logs.get(role)
        if f is None:
            os.makedirs(self.log_dir, exist_ok=True)
            name = f"{datetime.now():%m%d}_{self.tag}{datetime.fromtimestamp(self.t_start):%H%M%S}_{role}.csv"
            f = open(os.path.join(self.log_dir, name), "w", encoding="utf-8", newline="")
            f.write("SampleTimeFine,Acc_X,Acc_Y,Acc_Z,Gyr_X,Gyr_Y,Gyr_Z,Mag_X,Mag_Y,Mag_Z,Quat_W,Quat_X,Quat_Y,Quat_Z\n")
            self.logs[role] = f
        g = [v * k * 180 / math.pi for v in gyr_raw]       # 항상 deg/s 로 저장 (DOT CSV 와 같게)
        m = mag if mag is not None else (float("nan"),) * 3
        q = qref if qref is not None else (float("nan"),) * 4
        f.write(f"{st},{acc[0]:.5f},{acc[1]:.5f},{acc[2]:.5f},{g[0]:.4f},{g[1]:.4f},{g[2]:.4f},"
                f"{m[0]:.5f},{m[1]:.5f},{m[2]:.5f},{q[0]:.6f},{q[1]:.6f},{q[2]:.6f},{q[3]:.6f}\n")

    def close_logs(self):
        with self.lock:
            for f in self.logs.values():
                f.close()
            if self.logs:
                print(f"실시간 원자료 저장: {self.log_dir}")
            self.logs = {}

    # ---------- 명령 ----------
    def reset(self):
        with self.lock:
            for p in self.pipes.values():
                p.reset()
            self.need_cal = True
            self.hist = {j: [] for j in JOINTS}
            self.axis = {}

    def calibrate(self):
        with self.lock:
            self._calibrate()

    def _calibrate(self):
        self.qcal = {r: dict(p.q) for r, p in self.pipes.items()}
        self.need_cal = False
        self.hist = {j: [] for j in JOINTS}
        self.axis = {}
        print("자세 보정 (지금 자세 = 0)")

    # ---------- 화면용 ----------
    def snapshot(self):
        with self.lock:
            seg, err = {}, {}
            for r, p in self.pipes.items():
                seg[r] = {}
                for name, q in p.q.items():
                    c = self.qcal.get(r, {}).get(name)
                    qs = qmul(q, qconj(c)) if c is not None else q
                    seg[r][name] = [round(v, 5) for v in qs]
                err[r] = {k: round(v, 2) for k, v in p.err.items()}
            joints = self._joints(seg)
            states = {r: p.state for r, p in self.pipes.items()}
            return {"t": round(time.time() - self.t_start, 3), "src": self.src, "roles": self.roles,
                    "filters": self.names + ["REF"], "q": seg, "tilt_err": err, "joints": joints,
                    "axes": {j: [round(float(v), 4) for v in ax] for j, ax in self.axis.items()},
                    "state": states, "units": self.units, "calibrated": not self.need_cal}

    def _joints(self, seg):
        out = {}
        now = time.time()
        for j, (a, b) in JOINTS.items():
            if a not in seg or b not in seg:
                continue
            base = "REF" if "REF" in seg[a] and "REF" in seg[b] else next(
                (n for n in reversed(self.names) if n in seg[a] and n in seg[b]), None)
            if base is None:
                continue
            rv = {}
            for name in seg[a]:
                if name in seg[b]:
                    rel = qmul(qconj(seg[a][name]), seg[b][name])
                    rv[name] = a_rotvec(np.array(rel))
            h = self.hist[j]
            h.append(rv[base])
            if len(h) > 600:
                del h[:len(h) - 600]
            if (j not in self.axis or now - self._axis_t > 1.0) and len(h) > 30:
                H = np.degrees(np.array(h))
                w, v = np.linalg.eigh(np.cov(H.T))
                ax = v[:, -1]
                pr = H @ ax
                if np.percentile(pr, 98) < -np.percentile(pr, 2):
                    ax = -ax
                self.axis[j] = ax
            ax = self.axis.get(j)
            if ax is None:
                continue
            out[j] = {n: round(float(np.degrees(v @ ax)), 2) for n, v in rv.items()}
        if now - self._axis_t > 1.0:
            self._axis_t = now
        return out


# ------------------------------------------------------------------ 입력원
def replay_source(pipe, args, stop):
    found = io_dot.find_trials(args.replay) if os.path.isdir(args.replay) else {
        "FILE": {io_dot.role_from_name(os.path.splitext(os.path.basename(args.replay))[0]) or "R_SHK": args.replay}}
    if args.cond:
        found = {c: v for c, v in found.items() if args.cond.upper() in c.upper()}
    if not found:
        raise SystemExit("재생할 녹화 없음")
    cond = sorted(found)[0]
    paths = {r: p for r, p in found[cond].items() if r in pipe.roles}
    trials = {r: io_dot.read_csv(p, gyro_units="deg") for r, p in paths.items()}
    if len(trials) > 1:
        io_dot.align_common(trials)
    n = min(len(t) for t in trials.values())
    fs = next(iter(trials.values())).fs
    pipe.src = f"재생: {cond} ({n / fs:.0f} s, {fs:.0f} Hz, x{args.speed})"
    print(pipe.src)
    pipe.units, pipe.auto_units = "rad", False      # read_csv 가 이미 rad/s 로 바꿈
    data = {r: (tr.st.tolist(), tr.acc.tolist(), tr.gyr.tolist(),
                tr.mag.tolist() if tr.mag is not None else None,
                tr.ref.tolist() if tr.ref is not None else None) for r, tr in trials.items()}
    while not stop.is_set():
        t0 = time.time()
        i = 0
        while i < n and not stop.is_set():
            target = int((time.time() - t0) * fs * args.speed)
            while i < min(target, n):
                for r, (st, A, G, M, R) in data.items():
                    pipe.feed(r, st[i] % 2 ** 32, A[i], G[i], M[i] if M else None, tuple(R[i]) if R else None)
                i += 1
            time.sleep(0.004)
        if not args.loop:
            print("재생 끝 (--loop 이면 반복)")
            return
        pipe.reset()


def dot_source(pipe, args, stop):
    try:
        import movelladot_pc_sdk as sdk
    except ImportError:
        raise SystemExit("movelladot_pc_sdk 없음 → GAIT_PHASE_DETECTION\\dataset\\.venv_dot 의 python 으로 실행")

    def mac_norm(s):
        h = "".join(c for c in str(s) if c.isalnum()).upper()
        return ":".join(h[i:i + 2] for i in range(0, len(h), 2))

    with open(args.map, encoding="utf-8") as f:
        m = json.load(f)
    role_of = {mac_norm(v): k for k, v in m.items() if k in pipe.roles}
    q_in = queue.Queue(maxsize=20000)

    def vec(v):
        try:
            return tuple(float(x) for x in v.toNdArray())
        except Exception:
            return tuple(float(v[i]) for i in range(3))

    class H(sdk.XsDotCallback):
        def __init__(self):
            sdk.XsDotCallback.__init__(self)
            self.found = {}

        def onAdvertisementFound(self, pi):
            self.found.setdefault(mac_norm(pi.bluetoothAddress()), pi)

        def onDeviceStateChanged(self, dev, new, old):
            if new == sdk.XDS_Destructing:
                print(f"\n[연결 끊김] {role_of.get(mac_norm(dev.bluetoothAddress()), '?')}")

        def onLiveDataAvailable(self, dev, pk):
            try:
                role = role_of.get(mac_norm(dev.bluetoothAddress()))
                if role is None:
                    return
                st = pk.sampleTimeFine() if pk.containsSampleTimeFine() else int(time.time() * 1e6) % 2 ** 32
                acc = vec(pk.calibratedAcceleration()) if pk.containsCalibratedAcceleration() else None
                gyr = vec(pk.calibratedGyroscopeData()) if pk.containsCalibratedGyroscopeData() else None
                mag = vec(pk.calibratedMagneticField()) if pk.containsCalibratedMagneticField() else None
                qr = None
                if pk.containsOrientation():
                    q = pk.orientationQuaternion()
                    qr = (q.w(), q.x(), q.y(), q.z())
                q_in.put_nowait((role, st, acc, gyr, mag, qr))
            except queue.Full:
                pass
            except Exception as e:      # 콜백 안 예외는 SDK 를 멈추게 할 수 있음
                print(f"[콜백 오류] {e!r}")

    h = H()
    mgr = sdk.XsDotConnectionManager()
    mgr.addXsDotCallbackHandler(h)
    want = set(role_of)
    print(f"찾는 중: {sorted(role_of.values(), key=ROLES.index)} (최대 {args.scan_s} s)")
    mgr.enableDeviceDetection()
    t0 = time.time()
    while time.time() - t0 < args.scan_s and not want <= set(h.found):
        time.sleep(0.2)
    mgr.disableDeviceDetection()
    devs = {}
    for mac in sorted(want & set(h.found), key=lambda x: ROLES.index(role_of[x])):
        pi = h.found[mac]
        if not (mgr.openPort(pi) or mgr.openPort(pi)):
            print(f"[실패] {role_of[mac]} 연결: {mgr.lastResultText()}")
            continue
        d = mgr.device(pi.deviceId())
        if d is not None:
            devs[role_of[mac]] = d
    lost = [role_of[x] for x in want if role_of[x] not in devs]
    if lost:
        print(f"[주의] 연결 안 됨: {lost}")
    if not devs:
        raise SystemExit("연결된 센서 없음")
    modes = {"custom4": "XsPayloadMode_CustomMode4", "custom5": "XsPayloadMode_CustomMode5",
             "ratewmag": "XsPayloadMode_RateQuantitieswMag"}
    order = [args.payload] + [k for k in modes if k != args.payload]
    for role, d in devs.items():
        d.setOnboardFilterProfile("General")
        d.setOutputRate(args.rate)
        for k in order:
            if d.startMeasurement(getattr(sdk, modes[k])):
                print(f"[{role}] 실시간 시작: {k}, {d.outputRate()} Hz, 배터리 {d.batteryLevel()} %")
                break
        else:
            print(f"[실패] {role} 실시간 시작: {d.lastResultText()}")
    pipe.src = f"실시간 DOT: {sorted(devs, key=ROLES.index)}"
    warned = set()
    try:
        while not stop.is_set():
            try:
                role, st, acc, gyr, mag, qr = q_in.get(timeout=0.5)
            except queue.Empty:
                continue
            if acc is None or gyr is None:
                if role not in warned:
                    warned.add(role)
                    print(f"[주의] {role}: 가속도 · 자이로가 안 옴 → --payload ratewmag 또는 custom5 로")
                continue
            pipe.feed(role, st, acc, gyr, mag, qr)
    finally:
        for d in devs.values():
            try:
                d.stopMeasurement()
            except Exception:
                pass
        mgr.close()
        print("DOT 연결 닫음")


# ------------------------------------------------------------------ HTTP
def make_handler(pipe, fps):
    class Hd(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            u = urlparse(self.path)
            if u.path in ("/", "/index.html"):
                with open(os.path.join(HERE, "viewer.html"), "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/stream":
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                try:
                    while True:
                        self.wfile.write(b"data: " + json.dumps(pipe.snapshot()).encode() + b"\n\n")
                        self.wfile.flush()
                        time.sleep(1.0 / fps)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    return
            elif u.path == "/cmd":
                c = parse_qs(u.query).get("c", [""])[0]
                if c == "reset":
                    pipe.reset()
                elif c == "calibrate":
                    pipe.calibrate()
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"ok")
            else:
                self.send_error(404)
    return Hd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--replay", help="녹화 CSV 폴더 (또는 CSV 하나)")
    ap.add_argument("--cond", help="--replay 폴더에서 이 이름이 들어간 조건")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--map", default=os.path.join(ROOT, "record", "dot_sensors.json"))
    ap.add_argument("--roles", nargs="+", help="쓸 자리 (예: R_THI R_SHK R_FT). 실시간은 5 개 이하 권장")
    ap.add_argument("--payload", choices=["custom4", "custom5", "ratewmag"], default="custom4")
    ap.add_argument("--rate", type=int, default=60)
    ap.add_argument("--scan-s", type=int, default=30)
    ap.add_argument("--filters", nargs="+", default=ORDER)
    ap.add_argument("--params", help="필터 파라미터 JSON (tune.py 결과)")
    ap.add_argument("--init-s", type=float, default=1.0)
    ap.add_argument("--gyro-units", choices=["auto", "deg", "rad"], default="auto")
    ap.add_argument("--subject", default="LIVE", help="실시간 기록 파일 이름표")
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--fps", type=float, default=30)
    a = ap.parse_args()
    params = {}
    if a.params:
        with open(a.params, encoding="utf-8") as f:
            params = json.load(f)
    if a.roles:
        roles = a.roles
    elif a.replay:
        found = io_dot.find_trials(a.replay) if os.path.isdir(a.replay) else {}
        conds = [c for c in sorted(found) if not a.cond or a.cond.upper() in c.upper()]
        roles = sorted(found[conds[0]], key=ROLES.index) if conds else ["R_SHK"]
    else:
        with open(a.map, encoding="utf-8") as f:
            roles = [k for k in json.load(f) if k in ROLES]
    roles = sorted(roles, key=ROLES.index)
    log_dir = None if (a.replay or a.no_log) else os.path.join(ROOT, "data", "live_logs", datetime.now().strftime("%m%d"))
    pipe = Pipeline(roles, a.filters, params, a.init_s, a.gyro_units, log_dir, tag=a.subject)
    stop = threading.Event()
    src = replay_source if a.replay else dot_source
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(pipe, a.fps))
    srv.daemon_threads = True

    def run_source():
        try:
            src(pipe, a, stop)
        except SystemExit as e:
            print(f"[멈춤] {e}")
            threading.Thread(target=srv.shutdown, daemon=True).start()
        except Exception as e:
            print(f"[오류] 입력원: {e!r}")
            threading.Thread(target=srv.shutdown, daemon=True).start()

    th = threading.Thread(target=run_source, daemon=True)
    th.start()
    print(f"브라우저: http://localhost:{a.port}   (끝내기 Ctrl+C)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        th.join(timeout=5)
        pipe.close_logs()
        srv.server_close()


if __name__ == "__main__":
    main()
