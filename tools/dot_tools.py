"""Movella DOT 도구: 스트리밍 기록 · 원자료 정리 · 앱 기록(CSV) 가져오기.

센서 구성: Movella DOT (BLE) → PC.  리그(Arduino)는 USB 직렬로 이벤트 시각 "E,<code>,<us>"를 보낸다.

1) 스트리밍 기록 (실험 본 기록, 60 Hz 권장)
   python dot_tools.py stream --out ../data/E3_C2_r1.csv --sec 60 --rate 60 \
          --rig-port COM6 --rig-cmd P3 --sync
   → ../data/E3_C2_r1.raw.csv (원자료)와 ../data/E3_C2_r1.csv (분석용 표준 형식)를 만든다.

2) 원자료 다시 정리 (축·부호를 직접 지정하고 싶을 때)
   python dot_tools.py prepare ../data/E3_C2_r1.raw.csv --out ../data/E3_C2_r1.csv [--axis z --sign 1]

3) DOT 앱으로 센서 내부 기록(120 Hz)한 CSV + 같은 시간의 Arduino 로그를 합치기
   python dot_tools.py arduino-log --rig-port COM6 --sec 70 --rig-cmd P0 --out ../data/E3_rec_r1.ard.csv --twitch
   (기록 끝나면 앱에서 CSV 내보내기)
   python dot_tools.py import-app DOT_export.csv --arduino ../data/E3_rec_r1.ard.csv --out ../data/E3_rec_r1.csv

4) 연결 확인
   python dot_tools.py scan

표준 형식 = tools/logio.py가 읽는 CSV:
  t_us,ax,ay,az,gx,gy,gz,ev,ev_us,w,w_bw,w_1e,w_kf,w_fir,tilt,tilt_f
  a: g, g: deg/s, w: 시상면 각속도(자동 선택 축, 앞 스윙 +), ev: 1 HS / 2 TO / 3 SYNC, ev_us: 이벤트 시각(DOT 시계)
"""
import argparse
import os
import queue
import sys
import threading
import time

import numpy as np
import filters as F

G0 = 9.80665


# =============================================================================
# SDK 어댑터 — Movella DOT PC SDK (movelladot_pc_sdk) 이름은 이 클래스 안에만 둔다.
# SDK 버전에 따라 이름이 다르면 여기만 고치면 된다.
# =============================================================================
class DotStreamer:
    """DOT 하나에 연결해 (pc_time, sampleTimeFine_us, acc[3] m/s², gyr[3] deg/s)를 큐로 넘긴다."""

    PAYLOAD_CANDIDATES = ["XsPayloadMode_RateQuantities", "XsPayloadMode_RateQuantitieswMag",
                          "XsPayloadMode_CustomMode5", "XsPayloadMode_CustomMode4", "XsPayloadMode_CustomMode1"]

    def __init__(self, rate=60, address=None, scan_s=6.0):
        try:
            import movelladot_pc_sdk as sdk
        except ImportError:
            raise SystemExit(
                "movelladot_pc_sdk 를 찾을 수 없습니다.\n"
                " - Movella 홈페이지에서 'Movella DOT PC SDK'를 받아 설치하세요 (Windows 권장).\n"
                " - SDK 휠은 특정 Python 버전용입니다. 설치 안내서의 버전으로 가상환경을 만드세요.\n"
                " - 설치 후 SDK 폴더의 예제(receive data)가 먼저 동작하는지 확인하세요.")
        self.sdk = sdk; self.rate = rate; self.address = address; self.scan_s = scan_s
        self.q = queue.Queue(); self.found = []; self.device = None; self.manager = None
        self.n_packets = 0

        outer = self

        class _CB(sdk.XsDotCallback):
            def __init__(self):
                sdk.XsDotCallback.__init__(self)

            def onAdvertisementFound(self, port_info):
                outer.found.append(port_info)
                print(f"  발견: {port_info.bluetoothAddress()}")

            def onLiveDataAvailable(self, device, packet):
                pc = time.perf_counter()
                try:
                    stf = int(packet.sampleTimeFine())
                    acc = [float(v) for v in packet.calibratedAcceleration()]
                    gyr = [float(v) for v in packet.calibratedGyroscopeData()]
                except Exception as e:     # payload에 해당 데이터가 없을 때
                    print("패킷 해석 실패:", e); return
                outer.n_packets += 1
                outer.q.put((pc, stf, acc, gyr))

        self._cb = _CB()

    def connect(self):
        sdk = self.sdk
        self.manager = sdk.XsDotConnectionManager()
        self.manager.addXsDotCallbackHandler(self._cb)
        print(f"DOT 검색 {self.scan_s:.0f} s ... (센서를 흔들어 깨우세요)")
        self.manager.enableDeviceDetection(); time.sleep(self.scan_s); self.manager.disableDeviceDetection()
        cand = [p for p in self.found if not self.address or p.bluetoothAddress().lower() == self.address.lower()]
        if not cand:
            raise SystemExit("DOT를 찾지 못했습니다. 센서 전원(LED), PC 블루투스, 다른 앱(휴대폰) 연결 해제를 확인하세요.")
        port = cand[0]
        if not self.manager.openPort(port):
            raise SystemExit(f"연결 실패: {self.manager.lastResultText()}")
        try:
            self.device = self.manager.device(port.deviceId())
        except Exception:
            self.device = self.manager.device(port.bluetoothAddress())
        print(f"연결: {port.bluetoothAddress()}")
        if hasattr(self.device, "setOutputRate"):
            if not self.device.setOutputRate(self.rate):
                print(f"[경고] 출력 속도 {self.rate} Hz 설정 실패 → 기기 설정값 사용")
        return self

    def start(self):
        sdk = self.sdk
        for name in self.PAYLOAD_CANDIDATES:
            mode = getattr(sdk, name, None)
            if mode is not None and self.device.startMeasurement(mode):
                print(f"측정 시작: {name}, {self.rate} Hz"); self.payload = name
                return self
        names = [n for n in dir(sdk) if n.startswith("XsPayloadMode")]
        raise SystemExit("가속도+각속도를 주는 payload 모드를 시작하지 못했습니다. SDK가 가진 모드: " + ", ".join(names))

    def stop(self):
        try:
            self.device.stopMeasurement()
            self.manager.closeConnection() if hasattr(self.manager, "closeConnection") else self.manager.close()
        except Exception:
            pass


class RigSerial(threading.Thread):
    """Arduino 리그의 직렬 줄을 (pc_time, line)으로 모은다. 명령도 보낸다."""

    def __init__(self, port, baud=115200):
        super().__init__(daemon=True)
        import serial
        self.ser = serial.Serial(port, baud, timeout=0.05); self.lines = []; self.alive = True
        time.sleep(2.0)                                     # Uno는 포트를 열면 리셋됨

    def send(self, cmd):
        self.ser.write((cmd + "\n").encode())

    def run(self):
        buf = b""
        while self.alive:
            buf += self.ser.read(256)
            *ls, buf = buf.split(b"\n")
            pc = time.perf_counter()
            for ln in ls:
                t = ln.decode(errors="replace").strip()
                if t:
                    self.lines.append((pc, t))


# =============================================================================
# 원자료 → 표준 형식
# =============================================================================
def _unwrap_us(stf):
    """32비트 µs 카운터 되감김 풀기. 순서가 조금 뒤섞여 도착해도(BLE) 앞뒤 어느 쪽 건너뜀이든 처리."""
    stf = np.asarray(stf, dtype=np.int64)
    d = np.diff(stf)
    corr = np.where(d < -(1 << 31), 1, np.where(d > (1 << 31), -1, 0))
    wraps = np.concatenate([[0], np.cumsum(corr)])
    out = stf + wraps * (1 << 32)
    return out - (1 << 32) * int(np.floor(out.min() / (1 << 32)))


def _envelope_fit(x, y, keep=0.15, iters=3):
    """y = a + b·x 의 '아래 경계' 직선 (전송 지연이 가장 짧았던 점들). 반환 (a, b)."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = np.ones(len(x), bool)
    for _ in range(iters):
        b, a = np.polyfit(x[m], y[m], 1)
        r = y - (a + b * x)
        m = r <= np.quantile(r[m], keep) + 1e-12
        if m.sum() < 5:
            break
    b, a = np.polyfit(x[m], y[m], 1)
    return a, b


def choose_axis(gyr, axis=None, sign=None):
    names = "xyz"
    k = names.index(axis) if axis else int(np.argmax(np.std(gyr, axis=0)))
    w = gyr[:, k]
    if sign is None:   # 정강이: mid-swing 양의 피크가 가장 크다 → 큰 쪽이 +
        sign = 1.0 if np.percentile(w, 99.5) >= -np.percentile(w, 0.5) else -1.0
    return k, float(sign)


def tilt_from_acc(acc, k, w, fs):
    """회전축 k에 수직인 평면에서 중력 방향 각도(시작 1 s 대비). 부호는 w 적분과 같게."""
    i, j = [(1, 2), (2, 0), (0, 1)][k]
    ang = np.unwrap(np.arctan2(acc[:, j], acc[:, i]))
    n0 = max(5, int(fs))
    tilt = np.degrees(ang - np.median(ang[:n0]))
    iw = np.cumsum(w) / fs
    if np.dot(tilt - tilt.mean(), iw - iw.mean()) < 0:     # 각속도 적분과 같은 방향이 되게
        tilt = -tilt
    return tilt


def write_standard(path, t_us, acc_g, gyr, ev_times_us, ev_codes, fs, meta, axis=None, sign=None):
    k, sg = choose_axis(gyr, axis, sign)
    w = sg * gyr[:, k]
    tilt = tilt_from_acc(acc_g, k, w, fs)
    d = max(1, round(0.05 * fs))
    q = F.kalman_q_for_cutoff(10.0, fs, 1.0, "rts")
    cols = [w, F.butter_causal(w, 10.0, fs), F.one_euro(w, fs), F.kalman_family(w, fs, q, 1.0, (0,))[0],
            F.fir_fixed_lag(w, 10.0, fs, d)]
    tilt_f = F.butter_causal(tilt, 10.0, fs)
    n = len(t_us)
    ev = np.zeros(n, int); ev_us = np.zeros(n, np.int64)
    for tu, c in sorted(zip(ev_times_us, ev_codes)):
        idx = int(np.searchsorted(t_us, tu))
        while idx < n and ev[idx] != 0:          # 같은 샘플에 이벤트 두 개면 다음 샘플로
            idx += 1
        if 0 <= idx < n:
            ev[idx] = c; ev_us[idx] = int(round(tu))
    meta = dict(meta, fs=f"{fs:g}", sensor="movella_dot", w_axis=k, w_sign=f"{sg:g}", fc=10, fir_d=d,
                kf_q=f"{q:.0f}", kf_r=1, euro="8,0.01,10")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# " + " ".join(f"{a}={b}" for a, b in meta.items()) + "\n")
        f.write("t_us,ax,ay,az,gx,gy,gz,ev,ev_us,w,w_bw,w_1e,w_kf,w_fir,tilt,tilt_f\n")
        for i in range(n):
            f.write(f"{int(t_us[i])},{acc_g[i, 0]:.4f},{acc_g[i, 1]:.4f},{acc_g[i, 2]:.4f},"
                    f"{gyr[i, 0]:.3f},{gyr[i, 1]:.3f},{gyr[i, 2]:.3f},{ev[i]},{ev_us[i]},"
                    + ",".join(f"{c[i]:.3f}" for c in cols) + f",{tilt[i]:.3f},{tilt_f[i]:.3f}\n")
    print(f"[정리] {path}: {n} 샘플, {fs:g} Hz, 시상면 = g{'xyz'[k]} × {sg:+g}, 이벤트 "
          + ", ".join(f"{nm} {sum(1 for c in ev_codes if c == cd)}" for cd, nm in ((1, 'HS'), (2, 'TO'), (3, 'SYNC'))))


def _uniform(t_s, X, fs):
    """패킷 손실이 있으면 균일 격자로 선형 보간. 반환 (t_grid, X_grid, 손실 수)."""
    dt = 1.0 / fs
    grid = np.arange(t_s[0], t_s[-1] + dt / 2, dt)
    lost = int(len(grid) - len(t_s))
    Xg = np.column_stack([np.interp(grid, t_s, X[:, c]) for c in range(X.shape[1])])
    return grid, Xg, max(lost, 0)


def parse_rig_lines(rows):
    """rows: [(pc, line)] → T/E 점, 이벤트 목록"""
    clock, events = [], []
    for pc, ln in rows:
        p = ln.split(",")
        try:
            if p[0] == "T" and len(p) == 2:
                clock.append((pc, int(p[1])))
            elif p[0] == "E" and len(p) == 3:
                clock.append((pc, int(p[2]))); events.append((int(p[1]), int(p[2])))
        except ValueError:
            pass
    return clock, events


def prepare_raw(raw_path, out, axis=None, sign=None):
    D, A, meta = [], [], {}
    with open(raw_path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#"):
                for tok in line[1:].split():
                    if "=" in tok:
                        a, b = tok.split("=", 1); meta[a] = b
            elif line.startswith("D,"):
                p = line.split(","); D.append([float(x) for x in p[1:9]])
            elif line.startswith("A,"):
                _, pc, rest = line.split(",", 2); A.append((float(pc), rest))
    D = np.array(D)
    D = D[np.argsort(D[:, 0], kind="stable")]           # 도착(PC) 순서에서 32비트 되감김을 먼저 푼다
    stf = _unwrap_us(D[:, 1].astype(np.int64))
    order = np.argsort(stf, kind="stable"); D, stf = D[order], stf[order]
    keep = np.concatenate([[True], np.diff(stf) > 0]); D, stf = D[keep], stf[keep]
    fs = float(meta.get("rate", 0)) or 1e6 / np.median(np.diff(stf))
    t_s = (stf - stf[0]) * 1e-6
    # DOT 시계 ↔ PC 시계
    a_d, b_d = _envelope_fit(t_s, D[:, 0])
    # Arduino 시계 ↔ PC 시계 → 이벤트를 DOT 시계로
    clock, events = parse_rig_lines(A)
    ev_us, ev_c = [], []
    if len(clock) >= 5:
        cl = np.array(clock, float)
        a_a, b_a = _envelope_fit(cl[:, 1] * 1e-6, cl[:, 0])
        for c, us in events:
            pc = a_a + b_a * us * 1e-6
            ts = (pc - a_d) / b_d
            ev_us.append(stf[0] + ts * 1e6); ev_c.append(c)
    grid, X, lost = _uniform(t_s, D[:, 2:8], fs)
    t_us = (stf[0] + grid * 1e6).astype(np.int64)
    lat = (D[:, 0] - (a_d + b_d * t_s)) * 1000          # 최소 지연 대비 추가 BLE 지연 (ms)
    print(f"[BLE] 최소 지연 대비 추가 지연: 중앙값 {np.median(lat):.1f} ms, 95 % {np.percentile(lat, 95):.1f} ms, 손실 {lost}개")
    meta.update(ble_extra_ms_p50=f"{np.median(lat):.1f}", ble_extra_ms_p95=f"{np.percentile(lat, 95):.1f}")
    meta.update(source=os.path.basename(raw_path), lost_packets=lost,
                clock_note="events=Arduino→PC→DOT_envelope_fit(constant_BLE_latency_removed_in_analysis)")
    write_standard(out, t_us, X[:, 0:3] / G0, X[:, 3:6], ev_us, ev_c, fs, meta, axis, sign)


# ----------------------------------------------------------------------------- 앱 CSV
def read_app_csv(path):
    """DOT 앱 내보내기 CSV: 'SampleTimeFine' 이 있는 줄을 머리글로 찾는다. Acc_*(m/s²), Gyr_*(deg/s)."""
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        lines = f.readlines()
    h = next(i for i, l in enumerate(lines) if "sampletimefine" in l.lower())
    head = [c.strip() for c in lines[h].strip().split(",")]
    low = [c.lower() for c in head]
    col = lambda *names: next(low.index(n) for n in names if n in low)
    i_t = col("sampletimefine")
    i_a = [col(f"acc_{a}", f"acc{a}") for a in "xyz"]
    i_g = [col(f"gyr_{a}", f"gyr{a}", f"gyro_{a}") for a in "xyz"]
    rows = []
    for l in lines[h + 1:]:
        p = l.strip().split(",")
        if len(p) < len(head):
            continue
        try:
            rows.append([float(p[i_t])] + [float(p[i]) for i in i_a + i_g])
        except ValueError:
            continue
    return np.array(rows)


def detect_twitches(gyr, fs, min_gap=0.5):
    """정지 중 서보 꿈틀(동기 동작)의 시작 샘플들: 각속도 크기가 정지 잡음의 8배(최소 20 deg/s)를 넘는 구간의 시작."""
    g = np.linalg.norm(gyr - np.median(gyr[: int(fs)], axis=0), axis=1)
    sig = np.std(g[: int(fs)]) + 1e-6
    on = g > max(20.0, 8 * sig)
    starts = np.where(on[1:] & ~on[:-1])[0] + 1
    out = []
    for s in starts:
        if not out or s - out[-1] > min_gap * fs:
            out.append(s)
    return np.array(out)


def import_app(app_csv, ard_log, out, axis=None, sign=None):
    R = read_app_csv(app_csv)
    stf = _unwrap_us(R[:, 0].astype(np.int64))
    fs = 1e6 / np.median(np.diff(stf))
    t_s = (stf - stf[0]) * 1e-6
    grid, X, lost = _uniform(t_s, R[:, 1:7], fs)
    t_us = (stf[0] + grid * 1e6).astype(np.int64)
    rows = []
    with open(ard_log, encoding="utf-8") as f:
        for line in f:
            if line.startswith("A,"):
                _, pc, rest = line.rstrip("\n").split(",", 2); rows.append((float(pc), rest))
    _, events = parse_rig_lines(rows)
    syncs = [us for c, us in events if c == 3]
    tw = detect_twitches(X[:, 3:6], fs)
    if not syncs or len(tw) == 0:
        raise SystemExit("동기 꿈틀을 찾지 못했습니다 (Arduino SYNC 이벤트와 DOT 각속도 스파이크 둘 다 필요).")
    t_tw = grid[tw]
    # 첫 SYNC ↔ 첫 꿈틀, 둘 이상이면 마지막끼리로 시계 배율
    if len(syncs) >= 2 and len(t_tw) >= 2:
        scale = (t_tw[-1] - t_tw[0]) / ((syncs[-1] - syncs[0]) * 1e-6)
    else:
        scale = 1.0
    conv = lambda us: stf[0] + (t_tw[0] + (us - syncs[0]) * 1e-6 * scale) * 1e6
    ev_us = [conv(us) for _, us in events]; ev_c = [c for c, _ in events]
    meta = dict(source=os.path.basename(app_csv), lost_packets=lost, clock_scale=f"{scale:.6f}",
                clock_note="events=Arduino_SYNC↔DOT_twitch(servo_delay_constant_removed_in_analysis)")
    write_standard(out, t_us, X[:, 0:3] / G0, X[:, 3:6], ev_us, ev_c, fs, meta, axis, sign)


# =============================================================================
# 명령
# =============================================================================
def cmd_stream(a):
    rig = None
    if a.rig_port:
        rig = RigSerial(a.rig_port); rig.start()
    dot = DotStreamer(a.rate, a.address).connect().start()
    raw = a.out.replace(".csv", ".raw.csv")
    D = []
    try:
        time.sleep(1.0)
        for c in a.rig_cmd:
            rig.send(c); time.sleep(0.1)
        if a.sync and rig:
            time.sleep(2.0); rig.send("y")
        t0 = time.perf_counter(); synced_end = False
        while time.perf_counter() - t0 < a.sec:
            try:
                D.append(dot.q.get(timeout=0.2))
            except queue.Empty:
                pass
            if a.sync and rig and not synced_end and time.perf_counter() - t0 > a.sec - 2.5:
                if a.rig_cmd:
                    rig.send("P0")
                time.sleep(0.0); synced_end = True
                threading.Timer(1.5, lambda: rig.send("y")).start()
        while not dot.q.empty():
            D.append(dot.q.get())
    finally:
        dot.stop()
        if rig:
            rig.send("P0"); time.sleep(0.3); rig.alive = False
    with open(raw, "w", encoding="utf-8") as f:
        f.write(f"# dot_raw v1 rate={a.rate} payload={getattr(dot, 'payload', '')} note={a.note.replace(' ', '_')}"
                f" start={time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
        for pc, stf, acc, gyr in D:
            f.write(f"D,{pc:.6f},{stf}," + ",".join(f"{v:.5f}" for v in acc + gyr) + "\n")
        for pc, ln in (rig.lines if rig else []):
            f.write(f"A,{pc:.6f},{ln}\n")
    print(f"[원자료] {raw}: DOT 패킷 {len(D)}개 ({len(D) / a.sec:.1f} Hz)")
    prepare_raw(raw, a.out, a.axis, a.sign)


def cmd_arduino_log(a):
    rig = RigSerial(a.rig_port); rig.start()
    print("DOT 앱에서 기록을 시작하세요. 3 s 뒤 동기 꿈틀을 보냅니다.")
    time.sleep(3.0)
    if a.twitch:
        rig.send("y")
    time.sleep(3.0)
    for c in a.rig_cmd:
        rig.send(c)
    time.sleep(max(0.0, a.sec - 12))
    rig.send("P0"); time.sleep(3.0)
    if a.twitch:
        rig.send("y")
    time.sleep(3.0); rig.alive = False
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"# arduino_log start={time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
        for pc, ln in rig.lines:
            f.write(f"A,{pc:.6f},{ln}\n")
    print(f"saved {a.out}. 이제 DOT 앱에서 기록을 멈추고 CSV로 내보내세요.")


def cmd_scan(a):
    s = DotStreamer(a.rate)
    s.connect().start(); time.sleep(3.0); s.stop()
    print(f"3 s 동안 패킷 {s.n_packets}개 ({s.n_packets / 3:.1f} Hz)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("stream"); s.add_argument("--out", required=True); s.add_argument("--sec", type=float, default=60)
    s.add_argument("--rate", type=int, default=60); s.add_argument("--address")
    s.add_argument("--rig-port"); s.add_argument("--rig-cmd", action="append", default=[])
    s.add_argument("--sync", action="store_true"); s.add_argument("--note", default="")
    s.add_argument("--axis", choices=list("xyz")); s.add_argument("--sign", type=float)
    r = sp.add_parser("prepare"); r.add_argument("raw"); r.add_argument("--out", required=True)
    r.add_argument("--axis", choices=list("xyz")); r.add_argument("--sign", type=float)
    l = sp.add_parser("arduino-log"); l.add_argument("--rig-port", required=True); l.add_argument("--sec", type=float, default=70)
    l.add_argument("--rig-cmd", action="append", default=[]); l.add_argument("--out", required=True)
    l.add_argument("--twitch", action="store_true")
    i = sp.add_parser("import-app"); i.add_argument("app_csv"); i.add_argument("--arduino", required=True)
    i.add_argument("--out", required=True); i.add_argument("--axis", choices=list("xyz")); i.add_argument("--sign", type=float)
    c = sp.add_parser("scan"); c.add_argument("--rate", type=int, default=60)
    a = p.parse_args()
    {"stream": cmd_stream, "prepare": lambda a: prepare_raw(a.raw, a.out, a.axis, a.sign),
     "arduino-log": cmd_arduino_log, "import-app": lambda a: import_app(a.app_csv, a.arduino, a.out, a.axis, a.sign),
     "scan": cmd_scan}[a.cmd](a)


if __name__ == "__main__":
    main()
