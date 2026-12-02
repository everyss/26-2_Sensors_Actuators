"""latency_study 결과 여러 개 → 발표용 종합 (신호별 d* 분포, 속도별, 잡음 수준별, 난수 반복).

    python aggregate_latency.py [--out results/_final]

읽는 것: results/latency_ALL_foot (실제 DOT), results/latency_ALL_inject_<수준>_s<seed> (반합성)
d* (신호 하나): 그 신호의 '모든 계열 사후 최선' RMSE × (1 + tol) + tol_abs 안에 드는 실시간 구성 (인과 · 고정지연) 중
                가장 짧은 실효 지연 D (상호상관, ms). 못 들면 inf.
"""
import argparse
import glob
import os
import re

import numpy as np
import pandas as pd

FAM = {"kalman": "Kalman", "butter": "Butterworth", "oneeuro": "1€"}
COL = {"kalman": "#2ca02c", "butter": "#1f77b4", "oneeuro": "#ff7f0e"}
LEVELS = ["low", "mid", "high"]


def speed_of(sig):
    for k in ("SLOW", "NORM", "FAST"):
        if f"WALK_{k}" in sig:
            return k
    return "?"


def per_signal_dstar(df, tol, tol_abs):
    rows = []
    rt = df[~np.isinf(df["d"])]
    off = df[np.isinf(df["d"])]
    for sig, g in rt.groupby("signal"):
        base = off[off["signal"] == sig]["rmse_aligned"].min()
        thr = base * (1 + tol) + tol_abs
        for fam, gf in g.groupby("family"):
            ok = gf[gf["rmse_aligned"] <= thr]
            if len(ok):
                r = ok.loc[ok["D_ms"].idxmin()]
                rows.append({"signal": sig, "family": fam, "dstar": r["D_ms"], "d_ms": r["d_ms"], "params": r["params"],
                             "base": base})
            else:
                rows.append({"signal": sig, "family": fam, "dstar": np.inf, "d_ms": np.nan, "params": "", "base": base})
    out = pd.DataFrame(rows)
    out["speed"] = out["signal"].map(speed_of)
    out["subject"] = out["signal"].str.extract(r"_(S\d+)_")[0]
    return out


def envelope(df):
    best = df.loc[df.groupby(["signal", "family", "d"])["rmse_aligned"].idxmin()]
    cols = ["D_ms", "rmse_aligned", "HS_jitter_ms", "TO_jitter_ms", "HS_bias_ms", "TO_bias_ms", "HS_det_ms"]
    cols = [c for c in cols if c in best]
    return best.groupby(["family", "d"])[cols].mean().reset_index()


def q(x):
    x = np.asarray(x, float)
    fin = np.isfinite(x)
    if fin.mean() < 0.5:
        return f"도달 못 함 ({fin.sum()}/{len(x)})"
    med = np.median(x)
    lo, hi = np.percentile(x, [25, 75])
    s = lambda v: "∞" if np.isinf(v) else f"{v:.0f}"
    return f"{s(med)} [{s(lo)}–{s(hi)}]" + (f" ({fin.sum()}/{len(x)})" if fin.sum() < len(x) else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="results")
    ap.add_argument("--out", default=os.path.join("results", "_final"))
    ap.add_argument("--tol", type=float, default=0.10)
    ap.add_argument("--tol-abs", type=float, default=0.5)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    runs = {}
    for p in sorted(glob.glob(os.path.join(a.root, "latency_ALL_inject_*_s*", "curves.csv"))):
        m = re.search(r"inject_(\w+)_s(\d+)", p)
        runs[(m.group(1), int(m.group(2)))] = pd.read_csv(p)
    real = pd.read_csv(os.path.join(a.root, "latency_ALL_foot", "curves.csv"))

    # ---- 신호별 d*
    D = []
    for (lv, sd), df in runs.items():
        t = per_signal_dstar(df, a.tol, a.tol_abs)
        t["level"], t["seed"] = lv, sd
        D.append(t)
    D = pd.concat(D)
    D.to_csv(os.path.join(a.out, "dstar_per_signal.csv"), index=False)
    L = ["# 지연–정확도 종합 (S01 · S02 · S03, 걷기 7 녹화 × 좌우 = 14 신호)", "",
         f"d* = 신호마다 '사후 최선 RMSE × {1 + a.tol:.2f} + {a.tol_abs} deg/s' 안에 드는 가장 짧은 실효 지연 D (ms).",
         "표 값 = 중앙값 [사분위 범위], 신호 14 개 × 난수 3 번 = 42 개. (n/42) 는 도달한 개수.", "",
         "## 1. 반합성 (실제 보행 파형 + 잡음 · 착지 충격)", "",
         "| 잡음 수준 | 사후 최선 RMSE (deg/s) | Kalman | Butterworth | 1€ |", "|---|---|---|---|---|"]
    for lv in LEVELS:
        g = D[D.level == lv]
        if not len(g):
            continue
        base = g.groupby(["signal", "seed"])["base"].first().mean()
        L.append(f"| {lv} | {base:.2f} | " + " | ".join(q(g[g.family == f]["dstar"]) for f in FAM) + " |")
    L += ["", "### 속도별 (mid)", "", "| 속도 | 신호 수 | Kalman | Butterworth | 1€ |", "|---|---|---|---|---|"]
    g = D[D.level == "mid"]
    for sp in ("SLOW", "NORM", "FAST"):
        h = g[g.speed == sp]
        if len(h):
            L.append(f"| {sp} | {h.signal.nunique()} | " + " | ".join(q(h[h.family == f]["dstar"]) for f in FAM) + " |")
    L += ["", "### 피험자별 (mid)", "", "| 피험자 | Kalman | Butterworth | 1€ |", "|---|---|---|---|"]
    for sj, h in g.groupby("subject"):
        L.append(f"| {sj} | " + " | ".join(q(h[h.family == f]["dstar"]) for f in FAM) + " |")

    # ---- H3: 고정지연 칼만 · 버터워스가 d ≤ 25 ms 에서 사후 수준에 드는 신호 비율
    L += ["", "### H3 — 허용 지연 d ≤ 25 ms (3 표본) 로 사후 수준에 드는 신호 비율", "",
          "| 잡음 수준 | Kalman | Butterworth | 1€ |", "|---|---|---|---|"]
    for lv in LEVELS:
        df_all = pd.concat([df.assign(seed=sd) for (l2, sd), df in runs.items() if l2 == lv])
        rt = df_all[(~np.isinf(df_all["d"])) & (df_all["d_ms"] <= 25.1)]
        base = df_all[np.isinf(df_all["d"])].groupby(["signal", "seed"])["rmse_aligned"].min()
        cells = []
        for f in FAM:
            best = rt[rt.family == f].groupby(["signal", "seed"])["rmse_aligned"].min()
            ok = best <= base.reindex(best.index) * (1 + a.tol) + a.tol_abs
            cells.append(f"{100 * ok.mean():.0f} %")
        L.append(f"| {lv} | " + " | ".join(cells) + " |")

    # ---- 그림 1: 지연–정확도 (mid, 난수 평균 ± SD)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4), sharey=False)
    for ax, lv in zip(axs, LEVELS):
        envs = [envelope(df).assign(seed=sd) for (l2, sd), df in runs.items() if l2 == lv]
        if not envs:
            continue
        E = pd.concat(envs)
        for f in FAM:
            e = E[(E.family == f) & ~np.isinf(E.d)].groupby("d").agg(D=("D_ms", "mean"), r=("rmse_aligned", "mean"),
                                                                       s=("rmse_aligned", "std")).reset_index()
            ax.errorbar(e.D, e.r, yerr=e.s, fmt="o-", color=COL[f], label=FAM[f], ms=4, capsize=2)
            off = E[(E.family == f) & np.isinf(E.d)]["rmse_aligned"].mean()
            ax.axhline(off, color=COL[f], ls="--", lw=1)
        ax.set_xlim(-3, 110)
        ax.set_title(f"noise: {lv}")
        ax.set_xlabel("effective delay D (ms)")
        ax.grid(alpha=.3)
    axs[0].set_ylabel("delay-aligned RMSE (deg/s)")
    axs[0].legend()
    fig.suptitle("Delay–accuracy on real gait waveforms + injected noise (14 signals × 3 seeds; dashed = offline)")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig1_tradeoff_levels.png"), dpi=150)
    plt.close(fig)

    # ---- 그림 2: d* 분포 (수준 × 계열)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    xs = np.arange(len(LEVELS))
    for j, f in enumerate(FAM):
        meds, los, his = [], [], []
        for lv in LEVELS:
            v = D[(D.level == lv) & (D.family == f)]["dstar"].values
            v = np.where(np.isinf(v), 210, v)
            meds.append(np.median(v))
            los.append(np.median(v) - np.percentile(v, 25))
            his.append(np.percentile(v, 75) - np.median(v))
        ax.bar(xs + (j - 1) * 0.27, meds, 0.25, yerr=[los, his], color=COL[f], label=FAM[f], capsize=3)
    ax.axhline(200, color="gray", ls=":", lw=1)
    ax.text(2.45, 202, "not reached (≥200)", fontsize=8, color="gray", ha="right", va="bottom")
    ax.set_xticks(xs, [f"{lv}" for lv in LEVELS])
    ax.set_ylabel("d* = min effective delay to offline-level accuracy (ms)")
    ax.set_xlabel("injected noise level")
    ax.legend()
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig2_dstar_levels.png"), dpi=150)
    plt.close(fig)

    # ---- 그림 3: 이벤트 지터 vs d (mid)
    E = pd.concat([envelope(df) for (lv, sd), df in runs.items() if lv == "mid"])
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for ax, ev in zip(axs, ("HS", "TO")):
        for f in FAM:
            e = E[(E.family == f) & ~np.isinf(E.d)].groupby("d")[[f"{ev}_jitter_ms", "D_ms"]].mean().reset_index()
            ax.plot(1000 * e.d / 120, e[f"{ev}_jitter_ms"], "o-", color=COL[f], label=FAM[f])
        ax.set_title(f"{ev} timing jitter (mid noise)")
        ax.set_xlabel("allowed delay d (ms)")
        ax.set_ylabel("SD of timing error (ms)")
        ax.set_xlim(-3, 110)
        ax.grid(alpha=.3)
    axs[0].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig3_event_jitter.png"), dpi=150)
    plt.close(fig)

    # ---- 2. 실제 DOT (잡음 주입 없음): 이벤트 (정강이 기반 vs 발 IMU)
    env_r = real.loc[real.groupby(["signal", "family", "d"])["rmse_aligned"].idxmin()]
    k0 = env_r[(env_r.family == "kalman") & (env_r.d == 0)].copy()
    k0["speed"] = k0.signal.map(speed_of)
    L += ["", "## 2. 실제 DOT 자료 (잡음 주입 없음)", "",
          f"- 파형: 모든 계열 인과 출력의 지연 맞춘 RMSE ≤ "
          f"{env_r[(env_r.d == 0)].groupby('family')['rmse_aligned'].mean().max():.1f} deg/s "
          "(정강이 봉우리 ≈ 300 deg/s) → DOT 출력은 이미 깨끗해서 필터 차이가 거의 안 보임.",
          "- 이벤트: 정강이 자이로로 잡은 HS · TO 를 같은 다리 발 IMU 이벤트와 비교 (인과 칼만, 속도별 평균)", "",
          "| 속도 | 신호 | HS 차이 평균 (ms) | HS 지터 (ms) | TO 차이 평균 (ms) | TO 지터 (ms) |", "|---|---|---|---|---|---|"]
    for sp in ("SLOW", "NORM", "FAST"):
        h = k0[k0.speed == sp]
        if len(h):
            L.append(f"| {sp} | {len(h)} | {h.HS_bias_ms.mean():+.0f} | {h.HS_jitter_ms.mean():.1f} | "
                     f"{h.TO_bias_ms.mean():+.0f} | {h.TO_jitter_ms.mean():.1f} |")
    txt = "\n".join(L)
    open(os.path.join(a.out, "latency_summary.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
