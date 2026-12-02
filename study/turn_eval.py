"""제자리 180° 돌기 (TURN) 로 자세 필터의 방위 (yaw) 비교 — 대본 Q5 확장.

    python turn_eval.py data\\live\\1201\\dot data\\live\\1202\\dot [--params params/tuned_1130_S08.json] [--out results/turn]

프로토콜: 5 s 가만히 서기 ↔ 제자리에서 180° 돌기 반복.
지표 (필터마다, 센서 8 개 × 돌기 전부):
  돌기 각도 오차   정지 구간 사이 방위 변화 − (±180°)         → 자기장 왜곡 · 이득이 큰 9 축 필터가 흔들림
  되돌아옴 오차    두 번 돌고 난 방위 − 두 번 돌기 전 방위 (± 360°) → 같은 쪽을 보고 서 있으니 0 이어야
  정지 표류        정지 구간 안 방위 변화율 (°/s)              → 6 축은 자이로 편향만큼 흐름
참값 한계: 사람이 도는 각도는 정확히 180° 가 아니라 돌기마다 ± 몇 도. 그래서 'GYRO' (짧은 시간 자이로 적분, 거의 참값) 도
같이 보고, 필터 사이 차이를 본다.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from imufilt import io_dot  # noqa: E402
from imufilt.engine import run_trial  # noqa: E402
from imufilt.quat import a_yaw_about_z  # noqa: E402

STILL_DPS = 12.0


def still_segments(gyr, fs, min_s=1.5):
    g = np.degrees(np.linalg.norm(gyr, axis=1))
    k = int(0.3 * fs)
    gs = np.convolve(g, np.ones(k) / k, "same")
    still = gs < STILL_DPS
    edges = np.flatnonzero(np.diff(np.r_[0, still.astype(int), 0]))
    segs = [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a >= min_s * fs]
    return segs


def yaw_unwrapped(q):
    return np.degrees(np.unwrap(np.radians(a_yaw_about_z(q))))


def evaluate(trials, segs_ref, fs, params, init_s):
    rows = []
    for role, tr in trials.items():
        out, _, _ = run_trial(tr, params=params, init_s=init_s)
        if tr.ref is not None:
            out["XSENS"] = tr.ref
        for name, q in out.items():
            y = yaw_unwrapped(q)
            # 정지 구간 가운데 60 % 의 평균 방위
            H, drift = [], []
            for a, b in segs_ref:
                m = slice(a + int(0.2 * (b - a)), b - int(0.2 * (b - a)))
                H.append(np.mean(y[m]))
                drift.append((y[b - 1] - y[a]) / ((b - a) / fs))
            H = np.array(H)
            d = np.diff(H)
            for k, dk in enumerate(d):
                rows.append({"role": role, "filter": name, "kind": "turn", "k": k,
                             "value": abs(dk) - 180.0, "raw": dk})
            for k in range(len(H) - 2):
                c = H[k + 2] - H[k]
                rows.append({"role": role, "filter": name, "kind": "closure", "k": k,
                             "value": c - 360.0 * np.round(c / 360.0), "raw": c})
            for k, v in enumerate(drift):
                rows.append({"role": role, "filter": name, "kind": "still_drift", "k": k, "value": v, "raw": v})
    return rows


def md(t, nd=1):
    cols = list(t.columns)
    L = ["| 필터 | " + " | ".join(map(str, cols)) + " |", "|---" * (len(cols) + 1) + "|"]
    for i, r in t.iterrows():
        L.append(f"| {i} | " + " | ".join("" if pd.isna(v) else f"{v:.{nd}f}" for v in r.values) + " |")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="+")
    ap.add_argument("--params")
    ap.add_argument("--init-s", type=float, default=1.0)
    ap.add_argument("--out", default=os.path.join("results", "turn"))
    ap.add_argument("--summary-only", action="store_true", help="turn_rows.csv 로 요약만 다시")
    a = ap.parse_args()
    params = json.load(open(a.params, encoding="utf-8")) if a.params else None
    if params:
        params = {k: v for k, v in params.items() if not k.startswith("_")}
    os.makedirs(a.out, exist_ok=True)
    found = {}
    for fo in a.folder:
        found.update({c: v for c, v in io_dot.find_trials(fo).items() if "TURN" in c.upper()})
    allrows = []
    for cond, paths in ([] if a.summary_only else sorted(found.items())):
        trials = {r: io_dot.read_csv(p) for r, p in paths.items()}
        io_dot.align_common(trials)
        fs = np.median([t.fs for t in trials.values()])
        ref = trials.get("PELV") or next(iter(trials.values()))
        segs = still_segments(ref.gyr, fs)
        # 녹화 시작 정지 구간이 init_s 보다 길어야 초기 자세 · 편향이 맞음
        print(f"{cond}: 정지 구간 {len(segs)} 개 → 돌기 {len(segs) - 1} 번, 시작 정지 {segs[0][1] / fs if segs else 0:.1f} s")
        rows = evaluate(trials, segs, fs, params, a.init_s)
        for r in rows:
            r["cond"] = cond
            r["subject"] = cond.split("_")[1]
        allrows += rows
    if a.summary_only:
        df = pd.read_csv(os.path.join(a.out, "turn_rows.csv"))
    else:
        df = pd.DataFrame(allrows)
        df.to_csv(os.path.join(a.out, "turn_rows.csv"), index=False, float_format="%.3f")
    order = ["GYRO", "CF6", "MAHONY6", "MADGWICK6", "EKF6", "CF9", "MAHONY9", "MADGWICK9", "EKF9", "XSENS"]

    def agg(kind, absval=True):
        g = df[df.kind == kind].copy()
        if absval:
            g["value"] = g["value"].abs()
        t = g.groupby(["filter", "subject"])["value"].mean().unstack()
        t["전체"] = g.groupby("filter")["value"].mean()
        return t.reindex([f for f in order if f in t.index])

    T = agg("turn", absval=False)
    Ta = agg("turn")
    C = agg("closure")
    D = agg("still_drift")
    L = ["# 제자리 180° 돌기로 본 방위 (yaw) 정확도", "",
         f"센서 8 개 × 돌기 전부, 필터 파라미터 = {a.params or '기본값'}", "",
         "## 돌기 각도 오차 |Δψ| − 180° (평균, °) — 부호: + 더 돌았다고 봄", "", md(T), "",
         "## 돌기 각도 오차 절댓값 평균 (°)", "", md(Ta), "",
         "## 두 번 돌고 되돌아온 방위 오차 절댓값 평균 (°)", "", md(C), "",
         "## 정지 5 s 동안 방위 표류 절댓값 평균 (°/s)", "", md(D, 2), ""]
    txt = "\n".join(L)
    open(os.path.join(a.out, "summary.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
