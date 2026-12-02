"""여러 피험자 · 세션 결과 모으기 → 논문용 표 · 그림.

    python report.py results/1201_S01 results/1201_S02 ... [--out results/_report]
    python report.py results/*          (PowerShell 에서는 폴더를 하나씩 적거나 results 만 적기)

입력 = run_compare.py 결과 폴더들. 녹화 이름 <MMDD>_<피험자>_<조건> 에서 피험자 · 조건을 뽑는다.
출력:
  table_orientation.csv / .md  조건 × 필터: 기울기 · 방위 · 자세 RMSE 평균 ± SD (피험자 · 센서)
  table_joints.csv / .md       조건 × 관절 × 필터: RMSE · ROM 오차 · r
  fig_tilt_box.png             필터별 기울기 RMSE 상자그림 (조건별 색)
  fig_cycle_<관절>.png          보행 주기 정규화 관절각 평균 ± SD (필터 vs 기준)
  stats.md                     필터 간 Friedman 검정 (피험자 수 ≥ 3 일 때)
"""
import argparse
import glob
import os

import numpy as np
import pandas as pd

ORDER = ["GYRO", "CF6", "CF9", "MAHONY6", "MAHONY9", "MADGWICK6", "MADGWICK9", "EKF6", "EKF9"]


def split_cond(name):
    p = str(name).split("_")
    if len(p) >= 3 and p[0].isdigit():
        return p[1], "_".join(p[2:])
    return "?", str(name)


def load(dirs, fname):
    frames = []
    for d in dirs:
        f = os.path.join(d, fname)
        if os.path.exists(f):
            df = pd.read_csv(f)
            df["session"] = os.path.basename(os.path.normpath(d))
            frames.append(df)
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    sc = df["cond"].map(split_cond)
    df["subject"] = [s for s, _ in sc]
    df["condition"] = [c for _, c in sc]
    return df


def mean_sd(df, by, cols):
    g = df.groupby(by)[cols]
    m, s = g.mean(), g.std()
    out = m.copy().astype(object)
    for c in cols:
        out[c] = [f"{a:.2f} ± {b:.2f}" if not np.isnan(b) else f"{a:.2f}" for a, b in zip(m[c], s[c])]
    return out


def md(df):
    df = df.reset_index()
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.values]
    return "\n".join(lines)


def order_filters(df):
    df["filter"] = pd.Categorical(df["filter"], [f for f in ORDER if f in set(df["filter"])], ordered=True)
    return df


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--out", default=os.path.join("results", "_report"))
    a = ap.parse_args()
    dirs = []
    for d in a.dirs:
        if os.path.exists(os.path.join(d, "orientation.csv")):
            dirs.append(d)
        else:
            dirs += [os.path.dirname(p) for p in glob.glob(os.path.join(d, "*", "orientation.csv"))]
    dirs = [d for d in dirs if os.path.abspath(d) != os.path.abspath(a.out)]
    if not dirs:
        raise SystemExit("run_compare.py 결과 폴더가 없음")
    os.makedirs(a.out, exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    o = load(dirs, "orientation.csv")
    j = load(dirs, "joints.csv")
    txt = [f"# 필터 비교 보고 ({len(dirs)} 개 결과 폴더)", "", "기준 = Xsens 센서 안 필터. 값 = 평균 ± SD.", ""]
    if o is not None:
        o = order_filters(o)
        t = mean_sd(o, ["condition", "filter"], ["tilt_rmse", "heading_rmse", "att_rmse", "heading_drift_deg_min"])
        t.to_csv(os.path.join(a.out, "table_orientation.csv"))
        txt += ["## 자세 오차 (deg)", "", md(t), ""]
        conds = sorted(o["condition"].unique())
        fl = list(o["filter"].cat.categories)
        fig, ax = plt.subplots(figsize=(max(8, 1.1 * len(fl) * max(1, len(conds)) ** .5), 4.5))
        w = 0.8 / max(1, len(conds))
        for k, c in enumerate(conds):
            data = [o[(o["condition"] == c) & (o["filter"] == f)]["tilt_rmse"].values for f in fl]
            pos = np.arange(len(fl)) + (k - (len(conds) - 1) / 2) * w
            bp = ax.boxplot(data, positions=pos, widths=w * 0.9, patch_artist=True, showfliers=False)
            for b in bp["boxes"]:
                b.set_facecolor(plt.cm.tab10(k))
                b.set_alpha(.6)
            ax.plot([], [], "s", color=plt.cm.tab10(k), label=c)
        ax.set_xticks(range(len(fl)), fl, rotation=45, ha="right")
        ax.set_ylabel("Tilt error RMSE vs Xsens (deg)")
        ax.set_yscale("log")
        ax.grid(axis="y", alpha=.3, which="both")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(a.out, "fig_tilt_box.png"), dpi=150)
        plt.close(fig)
    if j is not None:
        j = order_filters(j)
        t = mean_sd(j, ["condition", "joint", "filter"], ["rmse", "rom_err", "r"])
        t.to_csv(os.path.join(a.out, "table_joints.csv"))
        txt += ["## 관절각 (deg)", "", md(t), ""]
        # Friedman: 피험자별 평균 RMSE (관절 · 조건 평균) 로 필터 비교
        per = j.groupby(["subject", "filter"], observed=True)["rmse"].mean().unstack("filter")
        if len(per) >= 3:
            from scipy.stats import friedmanchisquare
            per = per.dropna(axis=1)
            stat, p = friedmanchisquare(*[per[c].values for c in per.columns])
            txt += ["## 통계", "", f"Friedman (피험자 {len(per)} 명, 필터 {per.shape[1]} 개, 관절각 RMSE): "
                    f"χ² = {stat:.2f}, p = {p:.4g}. 사후 검정은 Wilcoxon + Holm 보정 권장.", ""]
    # 보행 주기 그림
    cyc = {}
    for d in dirs:
        for f in glob.glob(os.path.join(d, "cycles_*.npz")):
            z = np.load(f)
            for k in z.files:
                joint, name = k.split("__")
                if len(z[k]):
                    cyc.setdefault(joint, {}).setdefault(name, []).append(z[k])
    for joint, D in cyc.items():
        if "REF" not in D:
            continue
        fig, ax = plt.subplots(figsize=(7, 4.5))
        x = np.linspace(0, 100, 101)
        for name in ORDER + ["REF"]:
            if name not in D or name == "GYRO":
                continue
            A = np.concatenate(D[name])
            m, s = A.mean(0), A.std(0)
            ax.plot(x, m, lw=2.5 if name == "REF" else 1.2, color="k" if name == "REF" else None, label=name)
            if name == "REF":
                ax.fill_between(x, m - s, m + s, color="k", alpha=.12)
        ax.set_xlabel("Gait cycle (%, heel strike from shank angular velocity)")
        ax.set_ylabel(f"{joint} angle (deg)")
        ax.legend(ncol=3, fontsize=8)
        ax.grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(os.path.join(a.out, f"fig_cycle_{joint}.png"), dpi=150)
        plt.close(fig)
    with open(os.path.join(a.out, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(txt))
    print("\n".join(txt))
    print(f"\n→ {a.out}")


if __name__ == "__main__":
    main()
