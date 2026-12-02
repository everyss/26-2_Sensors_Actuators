"""센서를 이름표대로 붙였는지 신호로 확인 (걷기 녹화 필요).

    python check_placement.py data\\live\\1201\\dot --subject S01 [--cond WALK]

판정 근거 (센서 안 Xsens 쿼터니언으로 각속도를 지구 좌표로 돌려서 씀):
  1. 마디 종류: 각속도 p95 (골반 · 등 < 허벅지 < 정강이 ≈ 발), 디딤기 동안 발은 바닥에 붙어 거의 안 돎
     (|ω| < 30 °/s 비율이 정강이보다 큼), 착지 충격 가속도는 발 > 허벅지.
  2. 오른쪽 방향: 유각기 중간 정강이 각속도 (지구 좌표) 는 두 다리 모두 '사람의 오른쪽' 을 가리킨다.
  3. 같은 다리 묶기: 한 정강이의 유각기 중간 순간에
       같은 다리 허벅지 · 발 = 앞으로 크게 흔듦 (오른쪽 축 성분 +),
       반대 다리 허벅지 = 뒤로 (디딤기 엉덩이 폄, −), 반대 발 = 바닥에 붙어 ≈ 0.
  4. 좌우 (골반): 오른다리 유각기 중간에 골반은 오른쪽 엉덩이가 앞으로 돌고 (yaw 회전률 +),
     유각 쪽 (오른쪽) 골반이 내려가 있다 (기울기 각도 +). 둘 다 같은 쪽을 가리킬 때만 판정.
  5. 등 (BACK) · 골반 (PELV): 다리보다 각속도가 작아야 함.
"""
import argparse
import os
import sys

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from imufilt import io_dot  # noqa: E402
from imufilt.latency import sagittal  # noqa: E402
from imufilt.quat import a_conj, a_mul  # noqa: E402

LEG = ["THI", "SHK", "FT"]
KO = {"R": "오른", "L": "왼"}


def earth_gyro(tr):
    """센서 각속도 (rad/s) → 지구 좌표 (deg/s)."""
    w = np.concatenate([np.zeros((len(tr.gyr), 1)), tr.gyr], axis=1)
    return np.degrees(a_mul(a_mul(tr.ref, w), a_conj(tr.ref))[:, 1:])


def stride_period(x, fs):
    x = x - x.mean()
    ac = np.correlate(x, x, "full")[len(x) - 1:]
    lo, hi = int(0.7 * fs), int(2.0 * fs)
    return (lo + int(np.argmax(ac[lo:hi]))) / fs


def walking_part(trials, fs):
    """정강이 각속도가 큰 구간만 (앞뒤 정지 · 출발 빼고)."""
    shk = next(r for r in trials if r.endswith("SHK"))
    g = np.linalg.norm(np.degrees(trials[shk].gyr), axis=1)
    w = int(fs)
    act = np.array([np.median(g[i:i + w]) > 40 for i in range(0, len(g) - w, w)])
    idx = np.where(act)[0]
    if len(idx) < 10:
        return None
    return slice(idx[0] * w + 2 * w, idx[-1] * w - w)


def phase_lag(a, b, fs, T):
    """b 가 a 보다 늦은 정도 (보폭 비율, ±0.5 안). 상관 최대 지연."""
    a = (a - a.mean()) / (a.std() + 1e-9)
    b = (b - b.mean()) / (b.std() + 1e-9)
    L = int(0.5 * T * fs)
    best, bl = -np.inf, 0
    for l in range(-L, L + 1):
        r = np.mean(a[max(0, -l):len(a) - max(0, l)] * b[max(0, l):len(b) - max(0, -l)])
        if r > best:
            best, bl = r, l
    return bl / fs / T


def around(x, idx, w):
    return float(np.mean([x[max(0, i - w):i + w + 1].mean() for i in idx]))


def check(paths, cond):
    trials = {r: io_dot.read_csv(p) for r, p in paths.items()}
    io_dot.align_common(trials)
    fs = next(iter(trials.values())).fs
    out = {"cond": cond, "problems": [], "notes": []}
    sl = walking_part(trials, fs)
    if sl is None:
        print(f"\n=== {cond}: 걷기 구간이 짧음 (10 s 미만) → 건너뜀")
        out["notes"].append("걷기 구간 짧음")
        return out
    G = {r: earth_gyro(tr)[sl] for r, tr in trials.items()}
    S = {r: sagittal(tr.gyr[sl], fs) for r, tr in trials.items()}
    A = {r: np.linalg.norm(tr.acc[sl], axis=1) for r, tr in trials.items()}
    shk = [r for r in ("R_SHK", "L_SHK") if r in trials]
    T = stride_period(S[shk[0]], fs)
    out.update(stride_s=T, walk_s=(sl.stop - sl.start) / fs)
    print(f"\n=== {cond}: 걷기 구간 {out['walk_s']:.0f} s, 보폭 주기 {T:.2f} s")

    # 1) 마디 특징
    print(f"{'자리':6} {'|ω| p95 °/s':>11} {'|ω|<30 비율':>11} {'가속 p99 m/s²':>13}")
    feat = {}
    for r in sorted(trials, key=io_dot.ROLES.index):
        g = np.linalg.norm(G[r], axis=1)
        feat[r] = {"g95": float(np.percentile(g, 95)), "still": float(np.mean(g < 30)),
                   "a99": float(np.percentile(A[r], 99))}
        print(f"{r:6} {feat[r]['g95']:11.0f} {feat[r]['still']:11.2f} {feat[r]['a99']:13.1f}")
    for side in "RL":
        th, sh, ft = (f"{side}_{k}" for k in LEG)
        if all(k in feat for k in (th, sh, ft)):
            if not feat[th]["g95"] < feat[sh]["g95"]:
                out["problems"].append(f"{th} 각속도가 {sh} 보다 큼 → 허벅지 · 정강이가 바뀌었을 수 있음")
            if not feat[ft]["still"] > feat[sh]["still"]:
                out["problems"].append(f"{ft} 가 디딤기에 {sh} 보다 덜 멈춰 있음 → 발 · 정강이가 바뀌었을 수 있음")
            if not feat[ft]["a99"] > feat[th]["a99"]:
                out["problems"].append(f"{ft} 착지 충격이 {th} 보다 작음 → 발 위치 의심")
    legmin = min((feat[r]["g95"] for r in feat if r[2:] in LEG), default=1e9)
    for t in ("PELV", "BACK"):
        if t in feat and feat[t]["g95"] > legmin:
            out["problems"].append(f"{t} 각속도가 다리 센서보다 큼 → {t} 가 다리에 붙었을 수 있음")

    # 2) 같은 다리 묶기 (방위와 무관한 기준만: 센서마다 자기장으로 방위를 잡아 지구 좌표 방향은 센서끼리 안 맞을 수 있음)
    #    발: 정강이 유각기 중간에 같은 다리 발은 공중에서 크게 돌고, 반대 발은 바닥에 붙어 거의 안 돈다.
    #    허벅지: 같은 다리 허벅지는 정강이와 위상이 가깝고 (|지연| 작음), 반대 허벅지는 반 걸음 가까이 어긋남.
    msw = {}
    for r in shk:
        pk, _ = find_peaks(S[r], height=0.5 * np.percentile(S[r], 99), distance=int(0.6 * T * fs))
        msw[r] = pk
    print("\n같은 다리 묶기 (정강이 기준)")
    w = int(0.03 * fs)
    for r in shk:
        mag = {k: around(np.linalg.norm(G[k], axis=1), msw[r], w) for k in trials if k.endswith("FT")}
        lag = {k: phase_lag(S[r], S[k], fs, T) for k in trials if k.endswith("THI")}
        print(f"  {r} 유각기 중간의 발 |ω| (°/s): " + ", ".join(f"{k} {v:4.0f}" for k, v in mag.items())
              + " | 허벅지 위상차 (보폭): " + ", ".join(f"{k} {v:+.2f}" for k, v in lag.items()))
        if len(mag) == 2:
            best = max(mag, key=mag.get)
            if best[0] != r[0]:
                out["problems"].append(f"{r} 유각기에 움직이는 발이 {best} (이름표로는 반대 다리) → 발 좌우 바뀜 의심")
        if len(lag) == 2:
            best = min(lag, key=lambda k: abs(lag[k]))
            if best[0] != r[0]:
                out["problems"].append(f"{r} 와 위상이 맞는 허벅지가 {best} (이름표로는 반대 다리) → 허벅지 좌우 바뀜 의심")

    # 3a) 좌우 (센서 면 방향): 센서마다 자기 유각기 회전축 = 사람의 오른쪽 (자기 지구 좌표 안이라 방위 무관).
    #     센서 z 축 (윗면 수직) 을 지구 좌표로 돌려 그 오른쪽 축과 비교. 바깥쪽 (가쪽) 에 붙였으면
    #     오른다리 센서 면은 오른쪽 (+), 왼다리는 왼쪽 (−). 앞쪽에 붙였으면 ≈ 0 (판정 못 함).
    print("\n센서 면이 향하는 쪽 (자기 유각기 회전축 기준 cos; + 오른쪽, − 왼쪽, ≈0 앞/뒤)")
    face = {}
    for r in [x for x in sorted(trials, key=io_dot.ROLES.index) if x[2:] in ("THI", "SHK")]:
        pk, _ = find_peaks(S[r], height=0.5 * np.percentile(S[r], 99), distance=int(0.6 * T * fs))
        if len(pk) < 5:
            continue
        rx = G[r][pk].mean(0)
        rx[2] = 0
        rx /= np.linalg.norm(rx)
        q = trials[r].ref[sl]
        z = np.stack([2 * (q[:, 1] * q[:, 3] + q[:, 0] * q[:, 2]), 2 * (q[:, 2] * q[:, 3] - q[:, 0] * q[:, 1]),
                      1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2)], 1).mean(0)
        z[2] = 0
        c = float(np.dot(z / (np.linalg.norm(z) + 1e-9), rx))
        face[r] = c
        print(f"  {r}: {c:+.2f} → " + ("오른쪽" if c > 0.5 else "왼쪽" if c < -0.5 else "앞 또는 뒤"))
    for part in ("THI", "SHK"):
        a, b = face.get(f"R_{part}"), face.get(f"L_{part}")
        if a is not None and b is not None and abs(a) > 0.5 and abs(b) > 0.5:
            if a < 0 < b:
                out["problems"].append(f"{part}: R 센서 면이 왼쪽, L 센서 면이 오른쪽 → 바깥쪽에 붙였다면 좌우가 바뀜 "
                                       "(안쪽에 붙였다면 정상)")
            elif a * b > 0:
                out["notes"].append(f"{part}: 두 센서 면이 같은 쪽을 향함 → 한쪽은 안쪽 · 한쪽은 바깥쪽에 붙음")
    out["face"] = face

    # 3b) 좌우 (골반 yaw 회전률 = 지구 위 축 성분, 방위와 무관)
    #    오른다리가 앞으로 나가는 동안 골반 오른쪽이 앞으로 돈다 → 위에서 볼 때 반시계 (+).
    if "PELV" in G:
        yaw = G["PELV"][:, 2]
        print("\n좌우 (골반 yaw 회전률, 정강이 유각기 중간에서 표준화; 오른다리면 +, 왼다리면 −)")
        w = int(0.05 * fs)
        vals = {}
        for r in shk:
            vals[r] = around(yaw, msw[r], w) / (yaw.std() + 1e-9)
            print(f"  {r}: {vals[r]:+.2f} → {KO['R' if vals[r] > 0 else 'L']}다리")
        if len(vals) == 2 and vals.get("R_SHK", 0) * vals.get("L_SHK", 0) < 0 and min(map(abs, vals.values())) > 0.3:
            sig_right = max(vals, key=vals.get)
            if sig_right != "R_SHK":
                out["problems"].append("골반 회전으로 보면 R_SHK 쪽이 왼다리 → 다리 전체 좌우 바뀜 의심 "
                                       "(오른 · 왼 이름표를 통째로 바꿔 붙였을 가능성)")
        else:
            out["notes"].append("골반 회전이 약하거나 두 다리에서 같은 부호 → 좌우는 신호로 확정 못 함")
        if "BACK" in G:
            c = float(np.corrcoef(G["BACK"][:, 2], yaw)[0, 1])
            print(f"  BACK-PELV yaw 회전률 상관 r = {c:+.2f}")
            out["back_pelv_yaw_r"] = c
    print("\n판정:", "문제 없음" if not out["problems"] else "")
    for p in out["problems"]:
        print("  [문제]", p)
    for n in out["notes"]:
        print("  [참고]", n)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--subject")
    ap.add_argument("--cond", nargs="+", default=["WALK"])
    a = ap.parse_args()
    found = io_dot.find_trials(a.folder)
    found = {c: v for c, v in found.items() if any(k.upper() in c.upper() for k in a.cond)
             and (not a.subject or f"_{a.subject.upper()}_" in f"_{c.upper()}_")}
    if not found:
        raise SystemExit("걷기 녹화 없음")
    for c in sorted(found):
        check(found[c], c)


if __name__ == "__main__":
    main()
