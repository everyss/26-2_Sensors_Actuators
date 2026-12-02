"""다중 DOT 세션(8부위, 센서 내부 120 Hz 기록 → BLE 내보내기) 분석.

폴더 구조 (예: data/live/2026-12-01/dot):
  1201_S01_WALK_SLOW_L_SHK.csv  ...  <날짜>_<피험자>_<조건>_<부위>.csv
  1201_S01_session.json            (센서 정보, 녹화 시각)
부위: PELV, BACK, L_THI, R_THI, L_SHK, R_SHK, L_FT, R_FT
조건: TABLE(책상 위 정지), STATIC_STAND(서서 정지), WALK_SLOW(_1/_2), WALK_FAST, TURN

  python dot_session.py all ../data/live/2026-12-01/dot --out ../results/live/2026-12-01
     = qc → static → prepare(정강이 + 발 참값) → gait(필터 비교) → alias → 요약 README

센서 시계: 세션에서 DOT 동기화가 되어 있어 SampleTimeFine이 모든 센서에 공통이다
(첫 샘플 시각 차이 = 녹화 명령 간격). 그래서 발 센서에서 찾은 HS/TO 시각을 정강이 시간축에 그대로 쓴다.
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import filters as F
import dot_tools as DT
import analyze as AN
import logio

POS = ["PELV", "BACK", "L_THI", "R_THI", "L_SHK", "R_SHK", "L_FT", "R_FT"]
NAME_RE = re.compile(r"^(\d+)_(S\d+)_(.+)_(" + "|".join(POS) + r")\.csv$")


# ----------------------------------------------------------------------------- 읽기
def index(folder):
    idx = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        m = NAME_RE.match(os.path.basename(f))
        if m:
            idx[(m.group(2), m.group(3), m.group(4))] = f
    return idx


def load(path):
    """반환: t_us(공통 시계, 되감김 처리), acc(m/s²), gyr(deg/s), fs. 첫 줄(모두 0)은 버린다."""
    a = np.genfromtxt(path, delimiter=",", skip_header=1)
    a = a[~np.all(a[:, 1:7] == 0, axis=1)]
    stf = DT._unwrap_us(a[:, 0].astype(np.int64))
    fs = 1e6 / np.median(np.diff(stf))
    return stf, a[:, 1:4], a[:, 4:7], fs


# ----------------------------------------------------------------------------- QC
def cmd_qc(idx, out):
    lines = ["| 피험자 | 조건 | 부위 | 샘플 | 길이 (s) | fs (Hz) | 끊김 | 시간 역행 | 최대 각속도 (deg/s) | 최대 가속도 (m/s²) |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    bad = []
    for (s, c, p), f in sorted(idx.items()):
        t, acc, gyr, fs = load(f)
        d = np.diff(t); gaps = int((d > 1.5e6 / fs).sum()); back = int((d <= 0).sum())
        mg, ma = np.abs(gyr).max(), np.abs(acc).max()
        lines.append(f"| {s} | {c} | {p} | {len(t)} | {(t[-1] - t[0]) / 1e6:.1f} | {fs:.1f} | {gaps} | {back} | {mg:.0f} | {ma:.1f} |")
        if gaps or back or mg > 1950 or ma > 155:
            bad.append(f"{s} {c} {p}")
    lines.insert(0, f"- 파일 {len(idx)}개. 문제(끊김·역행·포화) 파일: {', '.join(bad) if bad else '없음'}\n")
    AN._write(out, "qc", lines)
    return bad


# ----------------------------------------------------------------------------- 정지 잡음
def cmd_static(idx, out):
    lines = ["| 피험자 | 조건 | 부위 | 자이로 SD x/y/z (deg/s) | 자이로 평균(바이어스) x/y/z | 가속도 크기 평균 (g) |",
             "|---|---|---|---|---|---:|"]
    sd_all = []
    for (s, c, p), f in sorted(idx.items()):
        if c not in ("TABLE", "STATIC_STAND"):
            continue
        t, acc, gyr, fs = load(f)
        n = len(t); k = slice(int(0.1 * n), int(0.9 * n))         # 앞뒤 10 % (센서 놓기·들기) 제외
        g = gyr[k]
        # 책상 위에서 건드린 구간 제외: 1 s 창 SD가 중앙값의 5배를 넘는 창 제거
        w = int(fs); segs = [g[i:i + w] for i in range(0, len(g) - w, w)]
        sds = np.array([s_.std(axis=0).max() for s_ in segs]); keep = sds < 5 * np.median(sds)
        gq = np.concatenate([s_ for s_, kk in zip(segs, keep) if kk])
        sd = gq.std(axis=0); mu = gq.mean(axis=0)
        if c == "TABLE":
            sd_all.append(sd)
        lines.append(f"| {s} | {c} | {p} | {sd[0]:.3f} / {sd[1]:.3f} / {sd[2]:.3f} | {mu[0]:+.2f} / {mu[1]:+.2f} / {mu[2]:+.2f} | "
                     f"{np.linalg.norm(acc[k], axis=1).mean() / 9.80665:.3f} |")
    if sd_all:
        sd_all = np.array(sd_all)
        R = float(np.median(sd_all ** 2))
        lines += ["", f"- 책상 위(TABLE) 자이로 잡음 SD 중앙값: **{np.median(sd_all):.3f} deg/s** → 칼만 측정 잡음 R ≈ {R:.4f} (deg/s)²",
                  "- STATIC_STAND는 몸의 미세한 흔들림(자세 동요)이 더해진 값이라 TABLE보다 크다."]
    AN._write(out, "static", lines)


# ----------------------------------------------------------------------------- 보행 준비
def walking_bout(w, fs):
    """보행 구간: mid-swing 피크가 이어지는 첫~마지막 피크."""
    ev = F.detect_events(w, fs)
    ms = ev["ms"]
    if len(ms) < 6:
        return None
    return ms[0] / fs, ms[-1] / fs, len(ms)


def foot_events(t_foot_us, gyr_foot, w_shank_on_foot_t, fs, trim=3):
    """발 센서 시상면 각속도로 HS/TO 참값. 축 = 분산 최대, 부호 = 정강이 각속도와 양의 상관.
    HS = 스윙 뒤 0 교차, TO = 스윙 앞 극소(밀기 최대)."""
    k = int(np.argmax(gyr_foot.std(axis=0)))
    wf = gyr_foot[:, k]
    if np.corrcoef(wf, w_shank_on_foot_t)[0, 1] < 0:
        wf = -wf
    ev = F.detect_events(wf, fs, hs_win=(0.02, 0.35), to_win=(0.03, 0.45))
    # HS = 스윙 피크 뒤 발 각속도가 처음 0 아래로 내려가는 순간 (선형 보간).
    # S03 영상(240 fps)으로 검증된 정의: 발 IMU − 영상 HS = +17 ± 4 ms (study/results/_final/REPORT.md §4)
    hs_idx = []
    for m in ev["ms"].astype(int):
        j = m
        while j < len(wf) - 1 and wf[j] > 0:
            j += 1
        if j < len(wf) - 1 and j - m < int(0.5 * fs):
            hs_idx.append(j - 1 + wf[j - 1] / (wf[j - 1] - wf[j]))
    ev["hs"] = np.array(hs_idx)
    hs = t_foot_us[0] + ev["hs"] / fs * 1e6
    to = t_foot_us[0] + ev["to"] / fs * 1e6
    ms = ev["ms"]
    if len(ms) > 2 * trim + 2:   # 보행 시작·끝 걸음 제외
        lo, hi = t_foot_us[0] + ms[trim] / fs * 1e6, t_foot_us[0] + ms[-trim - 1] / fs * 1e6
        hs = hs[(hs > lo) & (hs < hi)]; to = to[(to > lo) & (to < hi)]
    return hs, to, k, wf


def cmd_prepare(idx, outdir, conds=("WALK_SLOW", "WALK_SLOW_2", "WALK_NORM", "WALK_FAST")):
    # TURN(제자리 방향 전환)은 시상면 보행이 아니고, S02 WALK_SLOW_1은 40 s로 중단된 시도라 제외
    os.makedirs(outdir, exist_ok=True)
    made = []
    for (s, c, p), f in sorted(idx.items()):
        if c not in conds or p not in ("L_SHK", "R_SHK"):
            continue
        side = p[0]
        ff = idx.get((s, c, f"{side}_FT"))
        t, acc, gyr, fs = load(f)
        k, sg = DT.choose_axis(gyr)
        w = sg * gyr[:, k]
        ev_us, ev_c, info = [], [], "참값 없음"
        if ff:
            tf, accf, gyrf, fsf = load(ff)
            w_on_f = np.interp(tf, t, w)
            hs, to, kf, _ = foot_events(tf, gyrf, w_on_f, fsf)
            ev_us = list(hs) + list(to); ev_c = [1] * len(hs) + [2] * len(to)
            info = f"발 센서 축 {'xyz'[kf]}, HS {len(hs)}, TO {len(to)}"
        name = f"{s}_{c}_{side}"
        path = os.path.join(outdir, name + ".csv")
        DT.write_standard(path, t, acc / 9.80665, gyr, ev_us, ev_c, fs,
                          dict(source=os.path.basename(f), subject=s, condition=c, side=side,
                               truth="foot_gyro_same_clock"), "xyz"[k], sg)
        made.append((s, c, side, path, info))
        print(f"  {name}: {info}")
    return made


# ----------------------------------------------------------------------------- 그림: 참값 확인
def fig_truth_check(prepared, out):
    """정강이 파형 위에 발 참값 HS/TO를 겹친 그림 (참값이 제대로 잡혔는지 눈으로 확인)."""
    n = len(prepared)
    fig, axs = plt.subplots(n, 1, figsize=(13, 2.3 * n), squeeze=False)
    for i, (s, c, side, path, info) in enumerate(prepared):
        d, meta, fs = logio.load(path)
        hs, to = logio.events(d, 1), logio.events(d, 2)
        mid = hs[len(hs) // 2] if len(hs) else d["t"][len(d["t"]) // 2]
        m = (d["t"] > mid - 2.5) & (d["t"] < mid + 2.5)
        ax = axs[i, 0]
        ax.plot(d["t"][m], d["w"][m], "k", lw=1)
        for e, col in ((hs, "#c00000"), (to, "#0050c0")):
            for x in e[(e > mid - 2.5) & (e < mid + 2.5)]:
                ax.axvline(x, color=col, lw=1, ls="--")
        ax.set_ylabel("deg/s"); ax.set_title(f"{s} {c} {side} 정강이 (빨강 HS, 파랑 TO: 발 센서 참값)", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(out, "truth_check.png")); plt.close(fig)


# ----------------------------------------------------------------------------- 요약
def read_dstar(md):
    res = {}
    if not os.path.exists(md):
        return res
    for line in open(md, encoding="utf-8"):
        m = re.match(r"- (Butterworth|1euro|Kalman): \*\*(-?[\d.]+) ms\*\* \((.+)\)", line.strip())
        if m:
            res[m.group(1)] = (float(m.group(2)), m.group(3))
        m = re.match(r"- (Butterworth|1euro|Kalman): 조건 만족 설정 없음", line.strip())
        if m:
            res[m.group(1)] = None
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["qc", "static", "prepare", "gait", "alias", "all"])
    p.add_argument("folder"); p.add_argument("--out", required=True)
    p.add_argument("--prepared", help="정리된 정강이 CSV 폴더 (기본: <out>/prepared)")
    a = p.parse_args()
    idx = index(a.folder)
    os.makedirs(a.out, exist_ok=True)
    prep_dir = a.prepared or os.path.join(a.out, "prepared")
    if not idx:
        sys.exit("파일을 찾지 못했습니다: " + a.folder)
    if a.cmd in ("qc", "all"):
        cmd_qc(idx, a.out)
    if a.cmd in ("static", "all"):
        cmd_static(idx, a.out)
    prepared = None
    if a.cmd in ("prepare", "all"):
        prepared = cmd_prepare(idx, prep_dir)
        fig_truth_check([x for x in prepared if "WALK" in x[1]], a.out)
    if a.cmd in ("gait", "all"):
        files = sorted(glob.glob(os.path.join(prep_dir, "*.csv")))
        groups = {}
        for f in files:
            s, rest = os.path.basename(f)[:-4].split("_", 1)
            cond, side = rest.rsplit("_", 1)
            cond = "WALK_SLOW" if cond.startswith("WALK_SLOW") else cond
            groups.setdefault(cond, []).append(f)
            AN.cmd_gait([f], os.path.join(a.out, "gait", os.path.basename(f)[:-4]))
        for cond, fl in groups.items():                 # 조건별 묶음 (피험자 × 좌우)
            AN.cmd_gait(fl, os.path.join(a.out, "gait", "ALL_" + cond))
    if a.cmd in ("alias", "all"):
        fl = sorted(glob.glob(os.path.join(prep_dir, "*WALK_FAST*.csv"))) + sorted(glob.glob(os.path.join(prep_dir, "*WALK_SLOW_2*.csv")) + glob.glob(os.path.join(prep_dir, "S01_WALK_SLOW_*.csv")))
        AN.cmd_alias(fl, os.path.join(a.out, "alias"), factor=4)


if __name__ == "__main__":
    main()
