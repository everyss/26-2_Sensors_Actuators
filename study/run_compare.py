"""DOT 녹화 폴더 → 모든 필터 실행 → 지표 표 · 그림.

    python run_compare.py <CSV 폴더> [--out results/<이름>] [--params params/tuned.json] [--plot]

폴더 안 파일 이름 규칙 (dot_session.py 내보내기): <MMDD>_<피험자>_<조건>_<자리>.csv
조건 이름에 STATIC 또는 TABLE 이 들어가면 정지 표류 지표도 계산한다.
녹화마다 시작 init_s (기본 1 s) 는 가만히 서 있어야 한다 (초기 자세 · 관절 0° 기준).

결과 (out 폴더):
  orientation.csv  조건 × 자리 × 필터: 기울기 · 방위 · 자세 오차 (기준 = Xsens 센서 안 필터)
  joints.csv       조건 × 관절 × 필터: 관절각 RMSE · ROM · 상관
  static.csv       정지 녹화의 표류
  cost.csv         필터별 표본당 계산 시간 (µs, 이 PC 파이썬 기준)
  cycles_<조건>.npz 보행 주기 정규화 관절각 (report.py 그림용)
  fig_*.png        (--plot)
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from imufilt import io_dot  # noqa: E402
from imufilt.engine import run_trial  # noqa: E402
from imufilt.metrics import (gait_cycles, joint_angle, joint_compare, normalize_cycles,  # noqa: E402
                             orientation_errors, static_drift)


def process_condition(cond, paths, args, params):
    trials = {r: io_dot.read_csv(p) for r, p in paths.items()}
    for r, tr in trials.items():
        tr.role = r
    synced = io_dot.align_common(trials) if len(trials) > 1 else True
    if args.max_s:
        for tr in trials.values():
            n = int(args.max_s * tr.fs)
            io_dot._crop(tr, 0, min(n, len(tr)))
    fs = np.median([tr.fs for tr in trials.values()])
    dur = len(next(iter(trials.values()))) / fs
    print(f"\n=== {cond}: {sorted(trials, key=io_dot.ROLES.index)}  {dur:.0f} s  {fs:.0f} Hz"
          + ("" if synced else "  [동기화 안 된 녹화 → 관절각은 참고만]"))
    rows_o, rows_s, rows_c = [], [], []
    Q, series = {}, {}
    for role in sorted(trials, key=io_dot.ROLES.index):
        tr = trials[role]
        t0 = time.time()
        out, cost, info = run_trial(tr, names=args.filters, params=params, init_s=args.init_s,
                                    bias_init=not args.no_bias_init)
        if tr.ref is not None:
            out["REF"] = tr.ref
        Q[role] = out
        for name, c in cost.items():
            rows_c.append({"cond": cond, "role": role, "filter": name, "us_per_sample": c})
        for name, q in out.items():
            if name != "REF" and tr.ref is not None:
                ser, m = orientation_errors(q, tr.ref, tr.fs, args.init_s)
                rows_o.append({"cond": cond, "role": role, "filter": name, **m})
                series[(role, name)] = ser
            if is_static(cond, args):
                _, s = static_drift(q, tr.fs, args.init_s)
                rows_s.append({"cond": cond, "role": role, "filter": name, **s})
        b = info["gyro_bias_dps"]
        print(f"  {role:6} {len(tr):6d} 표본, 필터 {time.time() - t0:4.1f} s, "
              + (f"자이로 편향 {b} °/s 뺌" if b else "시작이 정지 아님 → 편향 안 뺌")
              + ("" if tr.ref is not None else "  (기준 쿼터니언 없음)"))

    rows_j, cyc_store = [], {}
    if not is_static(cond, args):
        for joint, (p, d) in io_dot.JOINTS.items():
            if p not in Q or d not in Q or "REF" not in Q[p] or "REF" not in Q[d]:
                continue
            ref_ang, axis = joint_angle(Q[p]["REF"], Q[d]["REF"], fs, args.init_s)
            side = joint[0]
            shank = trials.get(f"{side}_SHK")
            cycles = gait_cycles(shank.gyr, fs) if shank is not None else []
            cyc_store[f"{joint}__REF"] = normalize_cycles(ref_ang, cycles)
            for name in Q[p]:
                if name == "REF" or name not in Q[d]:
                    continue
                ang, _ = joint_angle(Q[p][name], Q[d][name], fs, args.init_s, axis=axis)
                rows_j.append({"cond": cond, "joint": joint, "filter": name, "n_cycles": len(cycles),
                               **joint_compare(ang, ref_ang)})
                cyc_store[f"{joint}__{name}"] = normalize_cycles(ang, cycles)
                series[(joint, name)] = ang
            series[(joint, "REF")] = ref_ang
    if cyc_store:
        np.savez_compressed(os.path.join(args.out, f"cycles_{cond}.npz"), **cyc_store)
    if args.plot:
        plot_condition(cond, series, fs, rows_o, rows_j, args)
    return rows_o, rows_j, rows_s, rows_c


def is_static(cond, args):
    return any(k in cond.upper() for k in args.static_keys)


def plot_condition(cond, series, fs, rows_o, rows_j, args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if rows_o:
        df = pd.DataFrame(rows_o)
        order = [f for f in df["filter"].unique()]
        fig, ax = plt.subplots(1, 2, figsize=(12, 4))
        for k, (col, lab) in enumerate([("tilt_rmse", "Tilt error RMSE (deg)"), ("heading_rmse", "Heading error RMSE (deg)")]):
            m = df.groupby("filter")[col].mean().reindex(order)
            ax[k].bar(range(len(order)), m.values, color="#8aa9d6")
            for i, f in enumerate(order):
                v = df[df["filter"] == f][col].values
                ax[k].plot(np.full(len(v), i), v, "k.", ms=4)
            ax[k].set_xticks(range(len(order)), order, rotation=45, ha="right")
            ax[k].set_ylabel(lab)
            ax[k].grid(axis="y", alpha=.3)
        fig.suptitle(f"{cond}: vs Xsens onboard filter (dots = sensors)")
        fig.tight_layout()
        fig.savefig(os.path.join(args.out, f"fig_{cond}_orientation.png"), dpi=130)
        plt.close(fig)
        # 방위 오차 시계열 (정강이 또는 첫 센서)
        roles = sorted({r for (r, n) in series if r in io_dot.ROLES}, key=io_dot.ROLES.index)
        role = next((r for r in ("R_SHK", "L_SHK") if r in roles), roles[0] if roles else None)
        if role:
            fig, ax = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
            for (r, n), ser in series.items():
                if r != role:
                    continue
                t = np.arange(len(ser["tilt"])) / fs
                ax[0].plot(t, ser["tilt"], lw=.7, label=n)
                ax[1].plot(t, ser["heading"], lw=.9, label=n)
            ax[0].set_ylabel("tilt err (deg)")
            ax[1].set_ylabel("heading err (deg)")
            ax[1].set_xlabel("time (s)")
            ax[0].legend(ncol=5, fontsize=8)
            ax[0].set_title(f"{cond} {role}")
            fig.tight_layout()
            fig.savefig(os.path.join(args.out, f"fig_{cond}_{role}_errors.png"), dpi=130)
            plt.close(fig)
    joints = sorted({j for (j, n) in series if j in io_dot.JOINTS})
    for joint in joints:
        ref = series[(joint, "REF")]
        t = np.arange(len(ref)) / fs
        mid = len(t) // 2
        w = slice(max(0, mid - int(5 * fs)), min(len(t), mid + int(5 * fs)))
        fig, ax = plt.subplots(figsize=(12, 4))
        for (j, n), ang in series.items():
            if j == joint:
                ax.plot(t[w], ang[w], lw=2.2 if n == "REF" else .9, color="k" if n == "REF" else None, label=n)
        ax.set_ylabel(f"{joint} angle (deg)")
        ax.set_xlabel("time (s)")
        ax.legend(ncol=5, fontsize=8)
        ax.grid(alpha=.3)
        ax.set_title(f"{cond} {joint} (10 s window, 0 = standing calibration)")
        fig.tight_layout()
        fig.savefig(os.path.join(args.out, f"fig_{cond}_{joint}.png"), dpi=130)
        plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out")
    ap.add_argument("--params", help="필터 파라미터 JSON (tune.py 결과)")
    ap.add_argument("--filters", nargs="+", help="일부만 (예: MADGWICK9 EKF9)")
    ap.add_argument("--init-s", type=float, default=1.0)
    ap.add_argument("--max-s", type=float, help="녹화 앞 몇 초만 (빠른 시험)")
    ap.add_argument("--only", nargs="+", help="이 조건 이름만 (부분 일치)")
    ap.add_argument("--static-keys", nargs="+", default=["STATIC", "TABLE"])
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--no-bias-init", action="store_true", help="시작 정지 구간 자이로 편향 빼기 끄기")
    args = ap.parse_args()
    params = {}
    if args.params:
        with open(args.params, encoding="utf-8") as f:
            params = json.load(f)
    found = io_dot.find_trials(args.folder)
    if args.only:
        found = {c: v for c, v in found.items() if any(o.upper() in c.upper() for o in args.only)}
    if not found:
        raise SystemExit(f"CSV 없음 (이름 끝이 _<자리>.csv 인 파일): {args.folder}")
    if not args.out:   # 기본: results/<MMDD>_<피험자>[_tuned]  (녹화 이름 앞 두 마디)
        first = sorted(found)[0].split("_")
        tag = "_".join(first[:2]) if len(first) >= 3 else os.path.basename(os.path.normpath(args.folder))
        args.out = os.path.join("results", tag + ("_" + os.path.splitext(os.path.basename(args.params))[0]
                                                  if args.params else ""))
    os.makedirs(args.out, exist_ok=True)
    print(f"결과 폴더: {args.out}")
    allr = [[], [], [], []]
    for cond, paths in found.items():
        for acc, rows in zip(allr, process_condition(cond, paths, args, params)):
            acc.extend(rows)
    names = ["orientation", "joints", "static", "cost"]
    for name, rows in zip(names, allr):
        if rows:
            pd.DataFrame(rows).to_csv(os.path.join(args.out, f"{name}.csv"), index=False, float_format="%.4f")
    with open(os.path.join(args.out, "run_info.json"), "w", encoding="utf-8") as f:
        json.dump({"folder": os.path.abspath(args.folder), "params": params, "init_s": args.init_s,
                   "bias_init": not args.no_bias_init,
                   "filters": args.filters, "time": time.strftime("%Y-%m-%d %H:%M:%S")}, f, ensure_ascii=False, indent=1)
    summarize(allr, args.out)


def md(df):
    """DataFrame → 마크다운 표 (tabulate 없이)."""
    df = df.reset_index()
    cols = [str(c) for c in df.columns]
    rows = [["" if pd.isna(v) else (f"{v:.2f}" if isinstance(v, float) else str(v)) for v in r] for r in df.values]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def summarize(allr, out):
    o, j, s, c = (pd.DataFrame(r) if r else None for r in allr)
    lines = [f"# 필터 비교 요약 ({out})", "", "기준 = Movella DOT 센서 안 Xsens 필터 쿼터니언 (참값 아님).", ""]
    if o is not None:
        t = o.groupby("filter")[["tilt_rmse", "tilt_p95", "heading_rmse", "heading_drift_deg_min", "att_rmse"]].mean()
        t = t.reindex([f for f in o["filter"].unique()])
        lines += ["## 자세 (모든 조건 · 센서 평균, deg)", "", t.round(2).pipe(md), ""]
    if j is not None:
        lines += ["## 관절각 RMSE (deg, 모든 조건 평균)", "", j.pivot_table(index="filter", columns="joint", values="rmse",
                                                                         sort=False).round(2).pipe(md), ""]
    if s is not None:
        lines += ["## 정지 표류", "", s.groupby("filter")[["tilt_end", "heading_end", "heading_drift_deg_min"]]
                  .mean().round(2).pipe(md), ""]
    if c is not None:
        lines += ["## 계산 시간 (µs/표본, 파이썬)", "", c.groupby("filter")["us_per_sample"].mean().round(1)
                  .to_frame().pipe(md), ""]
    txt = "\n".join(lines)
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as f:
        f.write(txt)
    print("\n" + txt)


if __name__ == "__main__":
    main()
