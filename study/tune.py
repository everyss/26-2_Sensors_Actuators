"""필터 파라미터 격자 탐색 (기준 = Xsens 센서 안 필터).

    python tune.py <CSV 폴더> --only NORMAL --max-s 120 --out params/tuned_S01.json

공정한 비교를 위해: 한 피험자 · 한 조건 (튜닝용) 에서 고른 값을 나머지 녹화 전체에 그대로 쓴다
(같은 녹화로 튜닝 · 평가하면 과적합). 기본값 결과와 튜닝 결과를 둘 다 보고하는 것을 권장.

목표 (--metric):
  auto   6 축 필터 = 기울기 RMSE, 9 축 필터 = 자세 RMSE (기울기 + 방위)
  tilt   모두 기울기 RMSE
  joint  관절각 RMSE 평균 (관절 쌍이 있는 녹화만)
"""
import argparse
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from imufilt import io_dot  # noqa: E402
from imufilt.engine import run_trial  # noqa: E402
from imufilt.filters import DEFAULTS  # noqa: E402
from imufilt.metrics import joint_angle, joint_compare, orientation_errors  # noqa: E402

GRID = {
    "CF6": {"tau_acc": [0.25, 0.5, 1, 2, 4, 8]},
    "CF9": {"tau_acc": [0.5, 1, 2, 4], "tau_mag": [1, 2, 5, 10, 20]},
    "MAHONY6": {"kp": [0.1, 0.25, 0.5, 1, 2, 4], "ki": [0, 0.01, 0.05]},
    "MAHONY9": {"kp": [0.1, 0.25, 0.5, 1, 2, 4], "ki": [0, 0.01, 0.05]},
    "MADGWICK6": {"beta": [0.005, 0.01, 0.02, 0.033, 0.05, 0.1, 0.2, 0.4]},
    "MADGWICK9": {"beta": [0.005, 0.01, 0.02, 0.033, 0.05, 0.1, 0.2, 0.4]},
    "EKF6": {"sigma_g": [0.005, 0.02, 0.05, 0.1], "sigma_a": [0.03, 0.1, 0.3, 1.0]},
    "EKF9": {"sigma_g": [0.005, 0.02, 0.05, 0.1], "sigma_a": [0.03, 0.1, 0.3, 1.0], "sigma_m": [0.1, 0.3, 1.0]},
}


def load(folder, only, max_s):
    found = io_dot.find_trials(folder)
    if only:
        found = {c: v for c, v in found.items() if any(o.upper() in c.upper() for o in only)}
    data = {}
    for cond, paths in found.items():
        trials = {r: io_dot.read_csv(p) for r, p in paths.items()}
        trials = {r: tr for r, tr in trials.items() if tr.ref is not None}
        if not trials:
            continue
        if len(trials) > 1:
            io_dot.align_common(trials)
        if max_s:
            for tr in trials.values():
                io_dot._crop(tr, 0, min(len(tr), int(max_s * tr.fs)))
        data[cond] = trials
    return data


def score(name, p, data, metric, init_s, bias_init):
    vals = []
    for cond, trials in data.items():
        Q = {}
        for role, tr in trials.items():
            out, _, _ = run_trial(tr, names=[name], params={name: p}, init_s=init_s, bias_init=bias_init)
            if name not in out:
                continue
            Q[role] = out[name]
            if metric in ("auto", "tilt"):
                _, m = orientation_errors(out[name], tr.ref, tr.fs, init_s)
                use_att = metric == "auto" and name.endswith("9")
                vals.append(m["att_rmse"] if use_att else m["tilt_rmse"])
        if metric == "joint":
            fs = next(iter(trials.values())).fs
            for joint, (a, b) in io_dot.JOINTS.items():
                if a in Q and b in Q:
                    ref, ax = joint_angle(trials[a].ref, trials[b].ref, fs, init_s)
                    est, _ = joint_angle(Q[a], Q[b], fs, init_s, axis=ax)
                    vals.append(joint_compare(est, ref)["rmse"])
    return float(np.mean(vals)) if vals else np.nan


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--max-s", type=float, default=120)
    ap.add_argument("--metric", choices=["auto", "tilt", "joint"], default="auto")
    ap.add_argument("--filters", nargs="+", default=list(GRID))
    ap.add_argument("--init-s", type=float, default=1.0)
    ap.add_argument("--no-bias-init", action="store_true")
    ap.add_argument("--out", default=os.path.join("params", "tuned.json"))
    a = ap.parse_args()
    data = load(a.folder, a.only, a.max_s)
    if not data:
        raise SystemExit("튜닝할 녹화가 없음 (기준 쿼터니언 있는 CSV 필요)")
    print(f"튜닝 자료: {[(c, sorted(t)) for c, t in data.items()]}")
    best, rows = {}, []
    for name in a.filters:
        keys = list(GRID[name])
        base = score(name, DEFAULTS[name], data, a.metric, a.init_s, not a.no_bias_init)
        cand = []
        for combo in itertools.product(*(GRID[name][k] for k in keys)):
            p = dict(zip(keys, combo))
            s = score(name, p, data, a.metric, a.init_s, not a.no_bias_init)
            cand.append((s, p))
            rows.append({"filter": name, **p, "score": s})
        s_best, p_best = min(cand, key=lambda x: (np.nan_to_num(x[0], nan=1e9)))
        best[name] = p_best
        print(f"{name:10} 기본 {base:6.2f}° → 최적 {s_best:6.2f}°  {p_best}")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({**best, "_tuned_on": {"folder": os.path.abspath(a.folder), "only": a.only,
                                         "metric": a.metric, "max_s": a.max_s}}, f, ensure_ascii=False, indent=1)
    pd.DataFrame(rows).to_csv(os.path.splitext(a.out)[0] + "_grid.csv", index=False, float_format="%.4f")
    print(f"→ {a.out}  (run_compare.py --params {a.out})")


if __name__ == "__main__":
    main()
