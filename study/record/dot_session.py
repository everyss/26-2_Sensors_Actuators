"""Movella DOT 7~8 개 세션 (다리 7 개 + 등 BACK): 연결 → 점검 → 자기 점검 → 동기화 → 조건별 녹화 → 내보내기.

환경: Windows 64 bit + Python 3.10 (SDK 휠이 cp37 ~ cp310 만 있음, 3.11 이상 안 됨)
      + 공식 Movella DOT PC SDK 2023.6 (저장소의 "DOT PC SDK 2023.6/" 폴더).

설치 (한 번만, Windows PowerShell, 저장소 폴더에서):
    py -3.10 -m venv .venv_dot
    .venv_dot\\Scripts\\pip install numpy "DOT PC SDK 2023.6\\SDK Files\\Python\\x64\\movelladot_pc_sdk-2023.6.0-cp310-none-win_amd64.whl"

실행:
    .venv_dot\\Scripts\\python live_tools\\dot_session.py --map live_tools\\dot_sensors.json --subject S01
    (USB 거치대로 내보내기만: ... dot_session.py --usb-export data\\live\\1126\\dot\\1126_S01_session.json)

세션 안 명령 (순서대로):
    status            배터리 · 펌웨어 · 상태 · 녹화 개수
    reconnect [초]    못 붙은 자리만 다시 찾아 연결 (독에서 빼고 켠 뒤, 동기화 전에)
    mag [초]          자기 왜곡 점검 (착용 후 제자리 걷기, 기본 15 s, 동기화 전에만)
    sync              PELV 를 기준으로 전부 동기화 (약 14 s)
    start <조건>      전부 동시 녹화 시작 (예: start WITHOUTEXO)
    stop              전부 녹화 멈춤
    export            이번 세션 녹화를 블루투스로 한 센서씩 내보내기 (짧은 녹화용)
    quit              동기화 끄고 연결 닫기

녹화 시작 · 멈춤 PC 시각, 센서별 녹화 번호 · MAC · deviceId 는 <날짜>_<피험자>_session.json 에 남는다.
센서 안 녹화는 이 도구가 지우지 않는다 (eraseFlash 안 부름).

근거: SDK 예제 Examples/python (xdpchandler.py, synchronization, onboard_recording, data_export),
      Movella DOT User Manual XD0502P Rev A (동기화 3.3.5, 녹화 3.3.6.2, Mag Norm ±0.2 2.6.2).
"""
import argparse
import faulthandler
import json
import math
import os
import re
import sys
import time
from datetime import datetime
from threading import Lock

try:
    import movelladot_pc_sdk as sdk
except ImportError:
    sys.exit("movelladot_pc_sdk 를 못 찾음. Windows + Python 3.10 가상환경에서 실행 (파일 맨 위 설치 참고).")

ROLES = ["PELV", "R_THI", "L_THI", "R_SHK", "L_SHK", "R_FT", "L_FT", "BACK"]
# 이름표 파일에 있는 자리만 연결한다 (BACK 을 빼면 예전처럼 7 개).
RATE_REC = 120          # 녹화 속도 (녹화에서만 120 가능)
RATE_LIVE = 60          # 실시간 전송 상한
FILTER = "General"
EXPORT_FIELDS = ["RecordingData_Timestamp", "RecordingData_Quaternion", "RecordingData_Euler",
                 "RecordingData_Acceleration", "RecordingData_AngularVelocity",
                 "RecordingData_MagneticField", "RecordingData_Status"]


def norm_mac(s):
    h = re.sub(r"[^0-9A-Fa-f]", "", str(s)).upper()
    return ":".join(h[i:i + 2] for i in range(0, len(h), 2))


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


class Handler(sdk.XsDotCallback):
    """SDK 콜백. 예제 xdpchandler.py 를 줄여서 센서별 상태로 바꿈."""

    def __init__(self):
        sdk.XsDotCallback.__init__(self)
        self.lock = Lock()
        self.found = {}            # mac -> XsPortInfo
        self.rec_stopped = set()   # mac
        self.export_done = set()   # mac
        self.export_n = {}         # mac -> 받은 패킷 수
        self.mag = {}              # mac -> [|B|]
        self.errors = []
        self.gone = set()          # mac: SDK 가 연결을 잃고 장치 객체를 없앤 센서

    def onDeviceStateChanged(self, device, new_state, old_state):
        # 연결이 끊기면 SDK 가 장치 객체를 지운다 (예제 xdpchandler 와 같음).
        # 지워진 객체를 계속 쓰면 access violation 으로 프로그램이 통째로 꺼지므로 표시해 둔다.
        if new_state == sdk.XDS_Destructing:
            mac = norm_mac(device.bluetoothAddress())
            with self.lock:
                self.gone.add(mac)
            print(f"\n[연결 끊김] {mac}")

    def onAdvertisementFound(self, port_info):
        with self.lock:
            self.found.setdefault(norm_mac(port_info.bluetoothAddress()), port_info)

    def onError(self, result, error_string):
        msg = f"{sdk.XsResultValueToString(result)}: {error_string}"
        print(f"\n[오류] {msg}")
        self.errors.append((now_iso(), msg))

    def onBatteryUpdated(self, device, level, charging):
        pass

    def onLiveDataAvailable(self, device, packet):
        if packet.containsCalibratedMagneticField():
            v = packet.calibratedMagneticField()
            n = math.sqrt(sum(v[i] * v[i] for i in range(len(v))))
            with self.lock:
                self.mag.setdefault(norm_mac(device.bluetoothAddress()), []).append(n)

    def onRecordingStopped(self, device):
        with self.lock:
            self.rec_stopped.add(norm_mac(device.bluetoothAddress()))

    def onRecordedDataAvailable(self, device, packet):
        mac = norm_mac(device.bluetoothAddress())
        with self.lock:
            self.export_n[mac] = self.export_n.get(mac, 0) + 1
            self.cur_n += 1        # USB 내보내기용: 한 번에 한 센서라 주소 없이 센다

    def onRecordedDataDone(self, device):
        with self.lock:
            self.export_done.add(norm_mac(device.bluetoothAddress()))
            self.cur_done = True

    cur_n = 0
    cur_done = False

    def onProgressUpdated(self, device, current, total, identifier):
        if total and total != 0xFFFF:
            print(f"\r  내보내는 중 {100.0 * current / total:5.1f} %", end="", flush=True)


def wait_until(cond, timeout, step=0.1):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(step)
    return cond()


class Session:
    def __init__(self, args):
        self.args = args
        with open(args.map, encoding="utf-8") as f:
            m = json.load(f)
        self.role_of = {norm_mac(v): k for k, v in m.items() if k in ROLES}
        missing = [r for r in ROLES if r not in m]
        if missing:
            print(f"[주의] 이름표 파일에 없는 자리: {missing}")
        self.date = datetime.now().strftime("%m%d")
        self.out = args.out or os.path.join("data", "live", self.date, "dot")
        os.makedirs(self.out, exist_ok=True)
        self.log_path = os.path.join(self.out, f"{self.date}_{args.subject}_session.json")
        self.log = {"subject": args.subject, "created": now_iso(), "sensors": {}, "conditions": [],
                    "synced": False, "events": []}
        if os.path.exists(self.log_path):      # 같은 날 다시 켠 경우 이어 쓰기
            with open(self.log_path, encoding="utf-8") as f:
                self.log = json.load(f)
            print(f"기존 세션 기록 이어 씀: {self.log_path} (조건 {len(self.log['conditions'])} 개)")
            self.log["synced"] = False   # 새로 켜면 동기화는 항상 풀린 상태 (녹화 전에 sync 다시)
        self.h = Handler()
        self.mgr = None
        self.dev = {}          # role -> XsDotDevice
        self.recording = None  # 진행 중인 조건 dict

    # ---------- 기록 ----------
    def save(self):
        tmp = self.log_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.log, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.log_path)

    def event(self, what, **kw):
        self.log["events"].append({"t_pc": time.time(), "iso": now_iso(), "what": what, **kw})
        self.save()

    # ---------- 연결 ----------
    def connect(self):
        ver = sdk.XsVersion()
        sdk.xsdotsdkDllVersion(ver)
        print(f"SDK {ver.toXsString()}")
        self.mgr = sdk.XsDotConnectionManager()
        self.mgr.addXsDotCallbackHandler(self.h)
        want = set(self.role_of)
        print(f"찾는 중... ({len(want)} 개, 최대 {self.args.scan_s} s)")
        self.mgr.enableDeviceDetection()
        wait_until(lambda: want <= set(self.h.found), self.args.scan_s, 0.2)
        self.mgr.disableDeviceDetection()
        lost = want - set(self.h.found)
        if lost:
            print(f"[주의] 못 찾음: {[self.role_of[m] for m in lost]} → 켜졌는지 · 다른 기기에 연결돼 있지 않은지 확인")
        # PELV 를 가장 먼저 연결 (앱 규칙과 같게, 동기화 기준 센서)
        order = sorted((m for m in want & set(self.h.found)), key=lambda m: ROLES.index(self.role_of[m]))
        for mac in order:
            pi = self.h.found[mac]
            ok = self.mgr.openPort(pi) or self.mgr.openPort(pi)   # 예제처럼 한 번 재시도
            if not ok:
                print(f"[실패] {self.role_of[mac]} {mac}: {self.mgr.lastResultText()}")
                continue
            d = self.mgr.device(pi.deviceId())
            if d is None:
                continue
            role = self.role_of[mac]
            self.dev[role] = d
            self.log["sensors"][role] = {"mac": mac, "device_id": d.deviceId().toXsString(),
                                         "tag": d.deviceTagName(), "fw": d.firmwareVersion().toXsString()}
        print(f"연결 {len(self.dev)}/{len(want)}: {sorted(self.dev, key=ROLES.index)}")
        self.event("connect", n=len(self.dev))
        self.configure(RATE_REC)
        self.status()

    def reconnect(self, secs=None):
        """못 붙은 자리만 다시 찾아 연결 (독에서 빼서 켠 뒤)."""
        self.prune()
        want = {mac for mac, role in self.role_of.items() if role not in self.dev}
        if not want:
            print("모든 자리 연결돼 있음")
            return
        if self.recording:
            print("녹화 중에는 안 함 → stop 먼저")
            return
        secs = secs or self.args.scan_s
        print(f"다시 찾는 중: {[self.role_of[m] for m in want]} (최대 {secs} s, 독에서 빼고 켜져 있어야 보임)")
        for m in want:
            self.h.found.pop(m, None)
        self.mgr.enableDeviceDetection()
        wait_until(lambda: want <= set(self.h.found), secs, 0.2)
        self.mgr.disableDeviceDetection()
        added = []
        for mac in sorted(want & set(self.h.found), key=lambda m: ROLES.index(self.role_of[m])):
            pi = self.h.found[mac]
            if not (self.mgr.openPort(pi) or self.mgr.openPort(pi)):
                print(f"[실패] {self.role_of[mac]} {mac}: {self.mgr.lastResultText()}")
                continue
            d = self.mgr.device(pi.deviceId())
            if d is None:
                continue
            role = self.role_of[mac]
            with self.h.lock:
                self.h.gone.discard(mac)
            self.dev[role] = d
            self.log["sensors"][role] = {"mac": mac, "device_id": d.deviceId().toXsString(),
                                         "tag": d.deviceTagName(), "fw": d.firmwareVersion().toXsString()}
            if not (d.setOnboardFilterProfile(FILTER) and d.setOutputRate(RATE_REC)):
                print(f"[실패] {role} 설정: {d.lastResultText()}")
            added.append(role)
        lost = want - set(self.h.found)
        if lost:
            print(f"[주의] 아직 못 찾음: {[self.role_of[m] for m in lost]}")
        time.sleep(1.0)        # 새 연결 때문에 다른 센서가 끊기는지 잠깐 지켜봄
        self.prune()
        print(f"새로 연결: {added} → 지금 {len(self.dev)}/{len(self.role_of)}")
        self.event("reconnect", added=added)
        if added and self.log["synced"]:
            print("[주의] 동기화 뒤에 붙은 센서는 동기화 안 됨 → sync 다시")
        if added:
            self.status()

    def prune(self):
        """연결이 끊겨 SDK 가 지운 센서를 목록에서 뺀다 (지워진 객체를 건드리면 프로그램이 꺼짐)."""
        with self.h.lock:
            gone = set(self.h.gone)
        mac_of = {r: m for m, r in self.role_of.items()}
        lost = [r for r in list(self.dev) if mac_of.get(r) in gone]
        for r in lost:
            del self.dev[r]
        if lost:
            print(f"[주의] 연결 끊긴 자리: {lost} → 지금 {len(self.dev)}/{len(self.role_of)}. "
                  f"블루투스 동시 연결 수 한계일 수 있음 (reconnect 로 다시 시도)")
            self.event("lost", roles=lost)
        return lost

    def configure(self, rate):
        for role, d in self.dev.items():
            ok_f = d.setOnboardFilterProfile(FILTER)
            ok_r = d.setOutputRate(rate)
            if not (ok_f and ok_r):
                print(f"[실패] {role} 설정 (필터 {ok_f}, {rate} Hz {ok_r}): {d.lastResultText()}")

    def status(self):
        self.prune()
        print(f"{'자리':6} {'MAC':17} {'배터리':>5} {'충전':>3} {'펌웨어':8} {'Hz':>4} {'녹화수':>4} 상태")
        fws = set()
        for role in sorted(self.dev, key=ROLES.index):
            d = self.dev[role]
            fw = d.firmwareVersion().toXsString()
            fws.add(fw)
            print(f"{role:6} {norm_mac(d.bluetoothAddress()):17} {d.batteryLevel():>4}% {int(d.isCharging()):>3} "
                  f"{fw:8} {d.outputRate():>4} {d.recordingCount():>5} {d.deviceState()}")
            if d.batteryLevel() < 30:
                print(f"  [주의] {role} 배터리 {d.batteryLevel()} %")
        if len(fws) > 1:
            print(f"[주의] 펌웨어가 섞여 있음 {fws} → 앱에서 같은 판으로 맞추기 (동기화 · 녹화 꼬임 위험)")

    # ---------- 자기 왜곡 ----------
    def magcheck(self, secs):
        if self.log["synced"]:
            print("동기화 뒤에는 실시간 측정을 안 함 (속도 설정을 바꿔야 해서). quit 후 다시 켜서 mag → sync 순서로.")
            return
        self.configure(RATE_LIVE)
        self.h.mag.clear()
        for d in self.dev.values():
            if not d.startMeasurement(sdk.XsPayloadMode_RateQuantitieswMag):
                print(f"[실패] 실시간 시작: {d.lastResultText()}")
        print(f"{secs} s 동안 제자리 걷기 · 트레드밀 위 · (exo 켠 경우) 모터 돌리며 몇 걸음")
        time.sleep(secs)
        for d in self.dev.values():
            d.stopMeasurement()
        self.configure(RATE_REC)
        res = {}
        print(f"{'자리':6} {'표본':>5} {'중앙값':>6} {'1 s 평균 최대 벗어남':>18} {'±0.2 넘은 시간 %':>16} 판정")
        for role in sorted(self.dev, key=ROLES.index):
            x = self.h.mag.get(norm_mac(self.dev[role].bluetoothAddress()), [])
            if len(x) < RATE_LIVE:
                print(f"{role:6} 표본 부족 ({len(x)})")
                continue
            med = sorted(x)[len(x) // 2]
            w = RATE_LIVE
            sm = [sum(x[i:i + w]) / w for i in range(0, len(x) - w + 1, w // 4)]
            dev_sm = max(abs(s - med) for s in sm)
            over = 100.0 * sum(abs(v - med) > 0.2 for v in x) / len(x)
            ok = dev_sm <= 0.2
            res[role] = {"n": len(x), "median": med, "max_dev_1s": dev_sm, "pct_over_0.2": over, "pass": ok}
            print(f"{role:6} {len(x):>5} {med:6.2f} {dev_sm:18.2f} {over:16.1f} {'통과' if ok else '왜곡 큼'}")
        self.event("magcheck", secs=secs, result=res)

    # ---------- 동기화 ----------
    def sync(self):
        if "PELV" not in self.dev:
            print("PELV 가 연결 안 됨 → 동기화 기준이 없음")
            return
        root = self.dev["PELV"].bluetoothAddress()
        print("동기화 중 (약 14 s, LED 가 같이 깜빡이면 성공)...")
        ok = self.mgr.startSync(root)
        if not ok and self.mgr.lastResult() == sdk.XRV_SYNC_COULD_NOT_START:
            print("  이미 동기화 상태인 센서가 있음 → 끄고 다시")       # 예제와 같은 처리
            self.mgr.stopSync()
            ok = self.mgr.startSync(root)
        if not ok:
            print(f"[실패] 동기화: {self.mgr.lastResultText()} → 센서를 몸 가까이 · PELV 가 가운데인지 확인 후 sync 다시")
            self.event("sync_fail", reason=self.mgr.lastResultText())
            return
        self.log["synced"] = True
        self.event("sync_ok", root="PELV")
        print("동기화 성공. 이제 start <조건> 을 여러 번 해도 다시 할 필요 없음.")

    # ---------- 녹화 ----------
    def start(self, cond):
        if self.recording:
            print(f"이미 {self.recording['name']} 녹화 중 → stop 먼저")
            return
        if not self.log["synced"] and not self.args.allow_unsynced:
            print("동기화 전 → sync 먼저 (동기화 없이 녹화하면 센서 사이 시각이 수십 ms 어긋남)")
            return
        cond = cond.upper()
        rec = {"name": cond, "t_pc_start0": time.time(), "iso_start": now_iso(), "per_sensor": {}}
        self.h.rec_stopped.clear()
        for role in sorted(self.dev, key=ROLES.index):
            d = self.dev[role]
            t = time.time()
            ok = d.startRecording()
            rec["per_sensor"][role] = {"t_pc_cmd": t, "ok": bool(ok),
                                       "ack": sdk.XsRecordingAcknowledgeResultToString(d.getRecordingAckResult())}
            if not ok:
                print(f"[실패] {role} 녹화 시작: {d.lastResultText()}")
        rec["t_pc_start1"] = time.time()
        time.sleep(0.5)
        for role, d in self.dev.items():
            try:
                rec["per_sensor"][role]["start_utc"] = d.getRecordingTime().startUTC()
            except Exception as e:            # 판마다 다를 수 있어 기록만 하고 넘어감
                rec["per_sensor"][role]["start_utc_err"] = str(e)
        self.recording = rec
        n_ok = sum(v["ok"] for v in rec["per_sensor"].values())
        print(f"● {cond} 녹화 중 ({n_ok}/{len(self.dev)}), 시작 명령 퍼짐 {1000 * (rec['t_pc_start1'] - rec['t_pc_start0']):.0f} ms")
        self.event("start", cond=cond, n_ok=n_ok)

    def stop(self):
        rec = self.recording
        if not rec:
            print("녹화 중 아님")
            return
        rec["t_pc_stop0"] = time.time()
        for role, d in self.dev.items():
            if not d.stopRecording():
                print(f"[실패] {role} 멈춤: {d.lastResultText()}")
        rec["t_pc_stop1"] = time.time()
        macs = {norm_mac(d.bluetoothAddress()) for d in self.dev.values()}
        if not wait_until(lambda: macs <= self.h.rec_stopped, 10):
            print("[주의] 멈춤 알림이 안 온 센서가 있음 → status 로 녹화 개수 확인")
        for role, d in self.dev.items():
            idx = d.recordingCount()      # 방금 끝난 녹화 = 마지막 번호 (예제 data_export 와 같음)
            info = d.getRecordingInfo(idx)
            rec["per_sensor"][role].update({"index": idx,
                                            "secs": None if info.empty() else info.totalRecordingTime(),
                                            "bytes": None if info.empty() else info.storageSize()})
        rec["iso_stop"] = now_iso()
        self.log["conditions"].append(rec)
        self.recording = None
        dur = rec["t_pc_stop0"] - rec["t_pc_start0"]
        secs = [v.get("secs") for v in rec["per_sensor"].values()]
        print(f"■ {rec['name']} 멈춤, PC 기준 {dur:.1f} s, 센서 기록 {secs}")
        self.event("stop", cond=rec["name"], secs=dur)

    # ---------- 내보내기 (블루투스) ----------
    def export(self):
        if self.recording:
            print("녹화 중에는 내보내기 안 함 → stop 먼저")
            return
        conds = self.log["conditions"]
        if not conds:
            print("이번 세션 녹화가 없음")
            return
        # 동기화가 켜진 채로는 블루투스 내보내기 시작이 Timeout 으로 실패함 (2026-11-30 S08, 8 개 전부).
        # 녹화가 끝났으니 동기화를 끈다. 녹화를 더 하려면 sync 를 다시 해야 한다.
        if self.log["synced"]:
            print("내보내기 전에 동기화 끔 (녹화를 더 하려면 나중에 sync 다시)")
            self.mgr.stopSync()
            self.log["synced"] = False
            self.event("sync_stop", why="export")
            time.sleep(2.0)
        fields = sdk.XsIntArray()
        for name in EXPORT_FIELDS:
            fields.push_back(getattr(sdk, name))
        n_ok = n_fail = 0
        for role in sorted(self.dev, key=ROLES.index):
            d = self.dev[role]
            mac = norm_mac(d.bluetoothAddress())
            if not d.selectExportData(fields):
                print(f"[실패] {role} 자료 고르기: {d.lastResultText()}")
                continue
            for rec in conds:
                ps = rec["per_sensor"].get(role, {})
                idx = ps.get("index")
                if not idx:
                    continue
                path = os.path.join(self.out, f"{self.date}_{self.args.subject}_{rec['name']}_{role}.csv")
                # 끝까지 받은 파일만 건너뜀. 실패해서 남은 빈 파일(머리줄만)은 다시 받는다.
                if os.path.exists(path) and ps.get("export", {}).get("done") and os.path.getsize(path) > 1024:
                    print(f"  있음, 건너뜀: {path}")
                    continue
                print(f"{role} {rec['name']} (녹화 {idx}) → {path}")
                self.h.export_done.discard(mac)
                self.h.export_n[mac] = 0
                if not d.enableLogging(path):
                    print(f"[실패] 파일 열기: {d.lastResultText()}")
                    continue
                started = False
                for attempt in range(3):          # 블루투스라 가끔 첫 요청이 Timeout
                    if d.startExportRecording(idx):
                        started = True
                        break
                    print(f"  시작 실패 ({d.lastResultText()}), {attempt + 1}/3 다시 시도")
                    time.sleep(2.0)
                if not started:
                    print(f"[실패] {role} 내보내기 시작 안 됨")
                    d.disableLogging()
                    if os.path.exists(path) and os.path.getsize(path) <= 1024:
                        os.remove(path)        # 빈 파일 남기지 않음
                    n_fail += 1
                    continue
                # 센서가 녹화 길이를 65535 (모름) 로 줄 때가 있어 PC 에서 잰 길이를 씀
                secs = ps.get("secs")
                if not secs or secs >= 65535:
                    secs = rec.get("t_pc_stop0", 0) - rec.get("t_pc_start0", 0) or 600
                # 받는 동안은 패킷 수가 계속 늘어나므로, 60 s 동안 안 늘면 멈춘 것으로 봄
                last = [time.time(), 0]

                def progressing():
                    n_now = self.h.export_n.get(mac, 0)
                    if n_now != last[1]:
                        last[0], last[1] = time.time(), n_now
                    return time.time() - last[0] < 60

                done = wait_until(lambda: mac in self.h.export_done or not progressing(), 120 + 30 * secs, 0.5)
                done = mac in self.h.export_done
                if not done:
                    d.stopExportRecording()
                d.disableLogging()
                n = self.h.export_n.get(mac, 0)
                exp = int(secs * RATE_REC)
                print(f"\n  {'끝' if done else '멈춤 (60 s 동안 안 들어옴)'}: 패킷 {n} (기대 약 {exp})")
                ps["export"] = {"path": path, "packets": n, "done": bool(done), "iso": now_iso()}
                self.save()
                n_ok += bool(done)
                n_fail += not done
        print(f"내보내기 끝: 성공 {n_ok}, 실패 {n_fail}" + (" → export 다시 하면 실패한 것만 받음" if n_fail else ""))

    def quit(self):
        if self.recording:
            self.stop()
        if self.log["synced"]:
            self.mgr.stopSync()
            self.log["synced"] = False
            self.event("sync_stop")
        self.mgr.close()
        print(f"세션 기록: {self.log_path}")

    def repl(self):
        cmds = {"status": lambda a: self.status(),
                "reconnect": lambda a: self.reconnect(int(a[0]) if a else None),
                "mag": lambda a: self.magcheck(int(a[0]) if a else 15),
                "sync": lambda a: self.sync(),
                "start": lambda a: self.start(a[0]) if a else print("start <조건> (예: start EXOON)"),
                "stop": lambda a: self.stop(),
                "export": lambda a: self.export()}
        print("명령: status | reconnect [초] | mag [초] | sync | start <조건> | stop | export | quit")
        while True:
            try:
                line = input("dot> ").strip()
            except (EOFError, KeyboardInterrupt):
                line = "quit"
            if not line:
                continue
            c, *a = line.split()
            self.prune()
            if c == "quit":
                self.quit()
                return
            if c in cmds:
                try:
                    cmds[c](a)
                except Exception as e:      # 한 명령이 실패해도 세션 (동기화 · 녹화) 은 유지
                    print(f"[오류] {c}: {e!r}")
            else:
                print("모르는 명령")


def cond_file_names(log):
    """조건 이름 → 파일 이름표. 한 세션에 같은 이름이 두 번 이상이면 차례로 _1, _2 … 를 붙인다
    (예: WALK_SLOW 를 중간에 멈추고 다시 녹화). 안 붙이면 나중 것이 앞 것을 덮어쓴다."""
    names = [rec["name"] for rec in log["conditions"]]
    seen, out = {}, []
    for n in names:
        if names.count(n) > 1:
            seen[n] = seen.get(n, 0) + 1
            out.append(f"{n}_{seen[n]}")
        else:
            out.append(n)
    return out


def _save_logs(logs):
    for sj, log in logs.items():
        tmp = sj + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)
        os.replace(tmp, sj)


def _ble_export_batches(mgr, h, order, todo, role_of, fields, logs, batch):
    """batch 개씩 동시에 연결해서 동시에 내보낸다. 센서 하나 안에서는 녹화를 차례로."""
    n_ok = n_fail = 0
    for b in range(0, len(order), batch):
        group = order[b:b + batch]
        print(f"\n=== 묶음: {[role_of[m] for m in group]}")
        jobs = []
        for mac in group:
            role, pi = role_of[mac], h.found[mac]
            if not (mgr.openPort(pi) or mgr.openPort(pi)):
                print(f"  [실패] {role} 연결: {mgr.lastResultText()}")
                n_fail += len(todo[mac])
                continue
            d = mgr.device(pi.deviceId())
            if d is None or not d.selectExportData(fields):
                print(f"  [실패] {role} 준비")
                mgr.closePort(pi)
                n_fail += len(todo[mac])
                continue
            print(f"  {role} 연결, 배터리 {d.batteryLevel()} %, 센서 안 녹화 {d.recordingCount()} 개")
            jobs.append([mac, role, pi, d, list(todo[mac])])
        active = {}

        def start_next(job):
            mac, role, pi, d, queue = job
            while queue:
                rec, idx, path = queue.pop(0)
                h.export_done.discard(mac)
                h.export_n[mac] = 0
                if not d.enableLogging(path):
                    print(f"  [실패] {role} 파일 열기")
                    continue
                for attempt in range(3):
                    if d.startExportRecording(idx):
                        active[mac] = {"job": job, "rec": rec, "path": path, "last": time.time(), "n": 0,
                                       "t0": time.time()}
                        print(f"  {role} 시작 (녹화 {idx} -> {os.path.basename(path)})")
                        return True
                    time.sleep(2.0)
                print(f"  [실패] {role} 시작: {d.lastResultText()}")
                d.disableLogging()
            return False
        for job in jobs:
            start_next(job)
        while active:
            time.sleep(1.0)
            line = []
            for mac, st in list(active.items()):
                n_now = h.export_n.get(mac, 0)
                if n_now != st["n"]:
                    st["n"], st["last"] = n_now, time.time()
                job = st["job"]
                role, d = job[1], job[3]
                finished = mac in h.export_done
                stalled = time.time() - st["last"] > 60
                if finished or stalled:
                    if not finished:
                        d.stopExportRecording()
                    d.disableLogging()
                    print(f"\n  {role} {os.path.basename(st['path'])}: {n_now} 샘플, {time.time() - st['t0']:.0f} s "
                          f"{'완료' if finished else '멈춤 (다시 실행하면 이것만 다시 받음)'}")
                    st["rec"]["per_sensor"][role]["export"] = {"path": st["path"], "packets": n_now,
                                                               "done": finished, "via": "ble", "iso": now_iso()}
                    _save_logs(logs)
                    n_ok += finished
                    n_fail += not finished
                    del active[mac]
                    start_next(job)
                else:
                    line.append(f"{role} {n_now}")
            if line:
                print("\r  " + " · ".join(line) + "      ", end="", flush=True)
        for job in jobs:
            mgr.closePort(job[2])
        time.sleep(1.0)
    return n_ok, n_fail


def ble_export(session_jsons, scan_s=40, batch=1):
    """블루투스로 내보내기. 세션 기록 여러 개를 한 번에 (센서마다 한 번 연결해서 모든 세션의 녹화를 받음).
    batch = 동시에 붙일 센서 수 (1 = 한 센서씩)."""
    if isinstance(session_jsons, str):
        session_jsons = [session_jsons]
    logs = {}
    for sj in session_jsons:
        with open(sj, encoding="utf-8") as f:
            logs[sj] = json.load(f)
    role_of = {}
    for sj, log in logs.items():
        for r, v in log["sensors"].items():
            mac = norm_mac(v["mac"])
            if mac in role_of and role_of[mac] != r:
                print(f"[주의] {mac} 가 세션마다 다른 자리: {role_of[mac]} / {r} ({os.path.basename(sj)})")
            role_of.setdefault(mac, r)
    mac_of = {r: m for m, r in role_of.items()}
    todo, used_idx = {}, {}
    for sj, log in logs.items():
        out = os.path.dirname(sj)
        date = os.path.basename(sj).split("_")[0]
        for rec, fname in zip(log["conditions"], cond_file_names(log)):
            if fname != rec["name"]:
                rec["file_name"] = fname
            for role, ps in rec["per_sensor"].items():
                mac = mac_of.get(role)
                idx = ps.get("index")
                if mac is None or not idx:
                    continue
                if idx in used_idx.setdefault(mac, {}):
                    print(f"[주의] {role} 녹화 {idx} 가 두 번 나옴: {used_idx[mac][idx]} / {fname}")
                used_idx[mac][idx] = fname
                path = os.path.join(out, f"{date}_{log['subject']}_{fname}_{role}.csv")
                if not (os.path.exists(path) and os.path.getsize(path) > 1024 and (ps.get("export") or {}).get("done")):
                    todo.setdefault(mac, []).append((rec, idx, path))
    if not todo:
        print("받을 것 없음 (전부 받음)")
        return
    for mac in todo:
        todo[mac].sort(key=lambda x: x[1])
    print("받을 것:")
    for mac in sorted(todo, key=lambda m: ROLES.index(role_of[m])):
        print(f"  {role_of[mac]:6} 녹화 {[i for _, i, _ in todo[mac]]}")
    h = Handler()
    mgr = sdk.XsDotConnectionManager()
    mgr.addXsDotCallbackHandler(h)
    print(f"블루투스 검색 (최대 {scan_s} s, 센서는 독에서 빼고 켜 두기)...")
    mgr.enableDeviceDetection()
    wait_until(lambda: set(todo) <= set(h.found), scan_s, 0.2)
    mgr.disableDeviceDetection()
    lost = [role_of[m] for m in todo if m not in h.found]
    if lost:
        print(f"[주의] 못 찾음: {lost} → 독에서 뺐는지 · 켜졌는지 확인 후 다시 실행 (받은 건 건너뜀)")
    fields = sdk.XsIntArray()
    for name in EXPORT_FIELDS:
        fields.push_back(getattr(sdk, name))
    order = sorted((m for m in todo if m in h.found), key=lambda m: ROLES.index(role_of[m]))
    _save_logs(logs)
    n_ok, n_fail = _ble_export_batches(mgr, h, order, todo, role_of, fields, logs, max(1, batch))
    mgr.close()
    print(f"\n블루투스 내보내기 끝: 성공 {n_ok}, 실패 {n_fail}" + (f", 못 찾음 {lost}" if lost else "")
          + (" → 같은 명령을 다시 실행하면 못 받은 것만 받음" if (n_fail or lost) else ""))


def usb_export_parallel(session_json):
    """독에 꽂힌 센서마다 프로세스를 하나씩 띄워 동시에 내보낸다 (하나씩 하면 너무 느리고, 기다리는 동안 센서가 USB 응답을 멈춤)."""
    import subprocess
    ports = usb_serial_ports()
    print(f"USB 포트 {len(ports)} 개 동시에 시작: {', '.join(ports)}")
    procs = []
    for port in ports:
        log_path = os.path.join(os.path.dirname(session_json), f"usb_export_{port}.log")
        f = open(log_path, "w", encoding="utf-8")
        p = subprocess.Popen([sys.executable, "-u", os.path.abspath(__file__), "--usb-export", session_json,
                              "--port", port, "--no-save"], stdout=f, stderr=subprocess.STDOUT,
                             env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        procs.append((port, p, f, log_path))
    for port, p, f, log_path in procs:
        p.wait()
        f.close()
        with open(log_path, encoding="utf-8") as fh:
            lines = [l.split("\r")[-1].rstrip() for l in fh.read().splitlines()]
        print(f"--- {port}")
        for l in lines[1:]:
            if l.strip():
                print(l)


def usb_export(session_json, only_ports=None, save=True):
    """USB 거치대로 내보내기 (긴 녹화). 세션 기록의 MAC · 녹화 번호로 파일 이름을 붙인다."""
    with open(session_json, encoding="utf-8") as f:
        log = json.load(f)
    out = os.path.dirname(session_json)
    date = os.path.basename(session_json).split("_")[0]
    role_of = {norm_mac(v["mac"]): r for r, v in log["sensors"].items()}
    h = Handler()
    mgr = sdk.XsDotConnectionManager()
    mgr.addXsDotCallbackHandler(h)
    # SDK 의 detectUsbDevices() 는 USB 에 응답 안 하는 센서(M = PELV) 하나 때문에 통째로 멈춘다.
    # 그래서 USB 시리얼(FTDI) 포트를 직접 하나씩 열고, 응답 없는 포트는 건너뛴다.
    com_ports = only_ports or usb_serial_ports()
    print(f"USB 포트 {len(com_ports)} 개: {', '.join(com_ports) or '없음'}")
    fields = sdk.XsIntArray()
    for name in EXPORT_FIELDS:
        fields.push_back(getattr(sdk, name))
    seen, n_ok, n_fail = set(), 0, 0
    for port in com_ports:
        pi = sdk.XsPortInfo()
        pi.setPortName(port)
        pi.setBaudrate(sdk.XBR_921k6)
        if not mgr.openPort(pi):
            print(f"  {port}: 응답 없음, 건너뜀 (PELV/M 센서면 세션 안 export 로 블루투스로 받기)")
            continue
        d = mgr.usbDevice(pi.deviceId())
        if d is None:
            continue
        mac = norm_mac(d.bluetoothAddress())
        role = role_of.get(mac)
        print(f"{port} {mac} → {role or '세션 기록에 없음'}, 녹화 {d.recordingCount()} 개")
        if role is None or not d.selectExportData(fields):
            continue
        seen.add(role)
        for rec in log["conditions"]:
            ps = rec["per_sensor"].get(role, {})
            idx = ps.get("index")
            if not idx:
                continue
            path = os.path.join(out, f"{date}_{log['subject']}_{rec['name']}_{role}.csv")
            # 끝까지 받은 기록이 있는 파일만 건너뜀 (중간에 끊긴 파일은 다시 받음)
            if os.path.exists(path) and os.path.getsize(path) > 1024 and (ps.get("export") or {}).get("done"):
                print(f"  있음, 건너뜀: {path}")
                continue
            # USB 장치는 콜백에서 블루투스 주소가 다르게 올 수 있어 주소 없이 센다 (한 번에 한 센서)
            with h.lock:
                h.cur_n, h.cur_done = 0, False
            if d.enableLogging(path) and d.startExportRecording(idx):
                last = [time.time(), 0]

                def progressing():
                    n_now = h.cur_n
                    if n_now != last[1]:
                        last[0], last[1] = time.time(), n_now
                    return time.time() - last[0] < 30

                wait_until(lambda: h.cur_done or not progressing(), 1800, 0.2)
                done = h.cur_done
                if not done:
                    d.stopExportRecording()
                print(f"\n  {rec['name']}: 패킷 {h.cur_n} → {path}"
                      + ("" if done else "  [멈춤, 다시 실행하면 처음부터 다시 받음]"))
                ps["export"] = {"path": path, "packets": h.cur_n, "done": done,
                                "via": "usb", "iso": now_iso()}
                n_ok += done
                n_fail += not done
            else:
                print(f"[실패] {role} {rec['name']}: {d.lastResultText()}")
                n_fail += 1
            d.disableLogging()
            if os.path.exists(path) and os.path.getsize(path) <= 1024 and not (ps.get("export") or {}).get("done"):
                os.remove(path)
    mgr.close()
    if save:       # 동시 실행(--no-save)일 때는 여러 프로세스가 같은 파일을 덮어쓰지 않게 저장 안 함
        with open(session_json, "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)
    if only_ports:
        print(f"\n{only_ports[0]} 끝: 성공 {n_ok}, 실패 {n_fail}")
        return
    missing = [r for r in log["sensors"] if r not in seen]
    print(f"\nUSB 내보내기 끝: 성공 {n_ok}, 실패 {n_fail}")
    if missing:
        print(f"USB 로 못 받은 자리: {missing} → 독에 꽂혔는지 확인. PELV(M) 는 USB 응답이 없어 세션 안 export(블루투스)로.")


def usb_serial_ports():
    """FTDI USB 시리얼 포트 (DOT 거치대). 레지스트리 SERIALCOMM 에서 \\Device\\VCP* 만."""
    import winreg
    ports = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM") as k:
            i = 0
            while True:
                try:
                    name, value, _ = winreg.EnumValue(k, i)
                except OSError:
                    break
                if "VCP" in name.upper():
                    ports.append(value)
                i += 1
    except OSError:
        pass
    return sorted(ports, key=lambda s: int("".join(c for c in s if c.isdigit()) or 0))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", help="자리 → MAC 이름표 JSON (live_tools/dot_sensors.example.json 참고)")
    ap.add_argument("--subject", default="S01")
    ap.add_argument("--out", help="저장 폴더 (기본 data/live/<MMDD>/dot)")
    ap.add_argument("--scan-s", type=int, default=30)
    ap.add_argument("--allow-unsynced", action="store_true", help="동기화 없이 녹화 허용 (시험용)")
    ap.add_argument("--usb-export", metavar="SESSION_JSON", help="USB 거치대로 내보내기만")
    ap.add_argument("--parallel", action="store_true", help="--usb-export 를 센서마다 동시에 (훨씬 빠름)")
    ap.add_argument("--ble-export", metavar="SESSION_JSON", nargs="+",
                    help="블루투스로 내보내기. 세션 기록 여러 개 한 번에 가능 (S01 S02 …)")
    ap.add_argument("--batch", type=int, default=8, help="--ble-export 때 동시에 받을 센서 수 (기본 8 = 전부)")
    ap.add_argument("--port", action="append", help=argparse.SUPPRESS)
    ap.add_argument("--no-save", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    # SDK(C++) 안에서 죽으면 파이썬 오류 없이 꺼지므로, 어디서 죽었는지 화면과 파일에 남김
    faulthandler.enable()
    _crash = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dot_crash.log"), "a", encoding="utf-8")
    _crash.write(f"\n=== {now_iso()} {' '.join(sys.argv)}\n")
    _crash.flush()
    faulthandler.enable(file=_crash, all_threads=True)
    if a.ble_export:
        ble_export(a.ble_export, batch=a.batch)
        return
    if a.usb_export:
        if a.parallel:
            usb_export_parallel(a.usb_export)
        else:
            usb_export(a.usb_export, only_ports=a.port, save=not a.no_save)
        return
    if not a.map:
        ap.error("--map 필요")
    s = Session(a)
    s.connect()
    s.repl()


if __name__ == "__main__":
    main()
