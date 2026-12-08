"""Version B — 반합성(실제 보행 파형 + 잡음·착지 충격 주입) 지연–정확도 연구 종합.

입력: study/results/latency_ALL_inject_<low|mid|high>_s<0|1|2>/curves.csv  (study/latency_study.py 결과)
  참값 = 실제 정강이 파형(영위상 Butterworth), 여기에 백색 잡음 + 발 IMU HS 시점 30 Hz 감쇠 진동을 더함
  수준: low 2/30, mid 5/80, high 10/150 deg/s (백색 SD / 충격 진폭), 난수 3개

d* (신호 하나, 난수 하나):
  common: 실시간 구성(인과·고정지연, 모든 파라미터) 중 RMSE(참값 대비, 지연 보정) ≤ (세 계열 사후 최선 RMSE) × (1+tol)
          인 것의 최소 실효 지연 D (상호상관, ms)   ← study/ REPORT와 같은 정의
  own   : 기준을 '그 계열의 사후 최선 RMSE'로
신호별 d* = 난수 3개의 중앙값 → 신호 단위로 통계 (본 분석 12 신호: 2 · 4 km/h).

  python study_B.py   → results/B_semisynth/REPORT_B.md, figB*.png
"""
import glob
import os
import re

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import analyze as AN  # 한글 글꼴 설정

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "study", "results")
OUT = os.path.join(ROOT, "results", "B_semisynth")
FAM = {"butter": "Butterworth", "oneeuro": "1€", "kalman": "칼만"}
COL = {"butter": "#1f5fad", "oneeuro": "#d9572b", "kalman": "#2e8b57"}
LEVELS = ["low", "mid", "high"]
MAIN_SPEEDS = ("SLOW", "FAST")   # 3명 모두 걸은 2 · 4 km/h (S03 NORM 3 km/h는 영상 검증 기록이라 제외)
LV_KO = {"low": "낮음 (2/30)", "mid": "중간 (5/80)", "high": "높음 (10/150)"}


def load():
    fr = []
    for f in sorted(glob.glob(os.path.join(SRC, "latency_ALL_inject_*_s*", "curves.csv"))):
        m = re.search(r"inject_(low|mid|high)_s(\d)", f)
        d = pd.read_csv(f)
        d["level"], d["seed"] = m.group(1), int(m.group(2))
        fr.append(d)
    df = pd.concat(fr, ignore_index=True)
    df["subject"] = df.signal.str.extract(r"_(S\d+)_")[0]
    df["speed"] = df.signal.str.extract(r"WALK_(SLOW|NORM|FAST)")[0]
    return df[df.speed.isin(MAIN_SPEEDS)]


def dstar(df, mode="common", tol=0.10):
    rows = []
    for (lv, seed, sig), g in df.groupby(["level", "seed", "signal"]):
        off = g[g["mode"] == "offline"]
        rt = g[g["mode"] != "offline"]
        best_all = off.rmse_aligned.min()
        for fam in FAM:
            base = best_all if mode == "common" else off[off.family == fam].rmse_aligned.min()
            ok = rt[(rt.family == fam) & (rt.rmse_aligned <= base * (1 + tol))]
            rows.append(dict(level=lv, seed=seed, signal=sig, subject=g.subject.iloc[0], speed=g.speed.iloc[0],
                             family=fam, dstar=ok.D_ms.min() if len(ok) else np.inf))
    d = pd.DataFrame(rows)
    # 신호별: 난수 3개 중앙값 (inf 포함 가능)
    return d.groupby(["level", "signal", "subject", "speed", "family"]).dstar.median().reset_index()


def fmt(x):
    x = np.asarray(x, float); fin = np.isfinite(x)
    if fin.sum() == 0:
        return f"도달 못 함 (0/{len(x)})"
    return f"{np.median(x[fin]):.0f} ms [{np.percentile(x[fin], 25):.0f}–{np.percentile(x[fin], 75):.0f}] ({fin.sum()}/{len(x)})"


def main():
    os.makedirs(OUT, exist_ok=True)
    df = load()
    N = df.signal.nunique()
    L = ["# Version B — 반합성 자료 (실제 보행 파형 + 잡음·착지 충격 주입)", "",
         f"- 신호 {df.signal.nunique()}개 (피험자 {df.subject.nunique()}명) × 잡음 3수준 × 난수 3개. 원 계산: `study/latency_study.py` (`study/results/latency_ALL_inject_*`)",
         "- 참값 = 실제 파형. RMSE는 참값 대비(지연 보정). 각 계열은 파라미터 격자(fc, 1€ 파라미터, 칼만 q) 중 최선",
         f"- d* = 실시간 구성 중 RMSE ≤ 기준 × 1.1 인 것의 최소 실효 지연 D (상호상관). 신호별 = 난수 3개 중앙값. 표: 중앙값 [사분위] (도달 신호 수/{df.signal.nunique()})", ""]
    dc, do = dstar(df, "common"), dstar(df, "own")
    L += ["## 1. d* — 공통 기준(세 계열 사후 최선) vs 계열별 자체 사후 기준", "",
          "| 잡음 | 기준 | Butterworth | 1€ | 칼만 |", "|---|---|---|---|---|"]
    for lv in LEVELS:
        for lab, d in (("공통", dc), ("자체", do)):
            cells = [fmt(d[(d.level == lv) & (d.family == f)].dstar) for f in FAM]
            L.append(f"| {LV_KO[lv]} | {lab} | " + " | ".join(cells) + " |")
    # 민감도: tol
    L += ["", "## 2. 민감도", "", "### 2-1. 허용 범위 tol (중간 잡음, 공통 기준)", "", "| tol | Butterworth | 1€ | 칼만 |", "|---|---|---|---|"]
    sens = []
    for tol in (0.05, 0.10, 0.20, 0.30):
        d = dstar(df[df.level == "mid"], "common", tol)
        L.append(f"| ±{int(tol * 100)} % | " + " | ".join(fmt(d[d.family == f].dstar) for f in FAM) + " |")
        for f in FAM:
            x = d[d.family == f].dstar; fin = np.isfinite(x)
            sens.append(dict(tol=tol, family=f, med=np.median(x[fin]) if fin.any() else np.nan))
    L += ["", "### 2-2. 속도별 (중간 잡음, 공통 기준)", "", "| 속도 | Butterworth | 1€ | 칼만 |", "|---|---|---|---|"]
    m = dc[dc.level == "mid"]
    for sp in ("SLOW", "NORM", "FAST"):
        s = m[m.speed == sp]
        if len(s):
            L.append(f"| {sp} | " + " | ".join(fmt(s[s.family == f].dstar) for f in FAM) + " |")
    L += ["", "### 2-3. 피험자별 (중간 잡음, 공통 기준)", "", "| 피험자 | Butterworth | 1€ | 칼만 |", "|---|---|---|---|"]
    for sj in sorted(m.subject.unique()):
        s = m[m.subject == sj]
        L.append(f"| {sj} | " + " | ".join(fmt(s[s.family == f].dstar) for f in FAM) + " |")
    # 통계
    L += ["", f"## 3. 통계 — 3명 묶음 (중간 잡음, 반복 단위 = 신호 {N}개)", ""]
    P = m.pivot(index="signal", columns="family", values="dstar")
    R = P.replace(np.inf, 1e3)               # 도달 못 함 = 가장 나쁜 순위
    fr = stats.friedmanchisquare(*[R[f] for f in FAM])
    L.append(f"- d* Friedman χ² = {fr.statistic:.1f}, p = {fr.pvalue:.2g} (도달 못 함은 최하위 순위로)")
    ps = []
    for a, b in (("kalman", "butter"), ("kalman", "oneeuro"), ("butter", "oneeuro")):
        diff = R[a] - R[b]
        p = stats.wilcoxon(R[a], R[b]).pvalue if np.any(diff != 0) else 1.0
        ps.append((a, b, p, int((R[a] < R[b]).sum()), int((R[a] == R[b]).sum())))
    ps.sort(key=lambda x: x[2])
    for i, (a, b, p, n_less, n_eq) in enumerate(ps):
        L.append(f"- {FAM[a]} vs {FAM[b]}: Wilcoxon p = {p:.2g}, Holm p = {min(1, p * (len(ps) - i)):.2g}; "
                 f"{FAM[a]} d*가 더 짧은 신호 {n_less}/{N} (같음 {n_eq})")
    # 같은 d (d=2) RMSE 비교
    mid = df[(df.level == "mid") & (df["mode"] != "offline")]
    best = mid.groupby(["signal", "seed", "family", "d"]).rmse_aligned.min().reset_index()
    b2 = best[best.d == 2].groupby(["signal", "family"]).rmse_aligned.median().unstack()
    fr2 = stats.friedmanchisquare(*[b2[f] for f in FAM])
    L += ["", "고정지연 d = 2 (16.7 ms)에서 RMSE (참값 대비, 계열별 최선 파라미터):", "",
          "| 계열 | 중앙값 [사분위] (deg/s) |", "|---|---|"]
    for f in FAM:
        L.append(f"| {FAM[f]} | {b2[f].median():.2f} [{b2[f].quantile(.25):.2f}–{b2[f].quantile(.75):.2f}] |")
    L.append(f"\n- Friedman χ² = {fr2.statistic:.1f}, p = {fr2.pvalue:.2g}; 칼만 < Butterworth 신호 {(b2['kalman'] < b2['butter']).sum()}/{N}, "
             f"칼만 < 1€ {(b2['kalman'] < b2['oneeuro']).sum()}/{N}, Wilcoxon 칼만 vs BW p = {stats.wilcoxon(b2['kalman'], b2['butter']).pvalue:.2g}")
    L += ["", "피험자 수준 (중간 잡음, 신호 중앙값):", "", "| 피험자 | Butterworth | 1€ | 칼만 |", "|---|---:|---:|---:|"]
    for sj in sorted(m.subject.unique()):
        s = m[m.subject == sj]
        cells = []
        for f in FAM:
            x = s[s.family == f].dstar; fin = np.isfinite(x)
            cells.append(f"{np.median(x[fin]):.0f} ms ({fin.sum()}/{len(x)})" if fin.any() else f"— (0/{len(x)})")
        L.append(f"| {sj} | " + " | ".join(cells) + " |")
    # 결론
    km = [np.median(dc[(dc.level == lv) & (dc.family == 'kalman')].dstar) for lv in LEVELS]
    bwm = [np.median(dc[(dc.level == lv) & (dc.family == 'butter')].dstar) for lv in LEVELS]
    bwn = [int(np.isfinite(dc[(dc.level == lv) & (dc.family == 'butter')].dstar).sum()) for lv in LEVELS]
    oen = [int(np.isfinite(dc[(dc.level == lv) & (dc.family == 'oneeuro')].dstar).sum()) for lv in LEVELS]
    oeo = [np.median(do[(do.level == lv) & (do.family == 'oneeuro')].dstar) for lv in LEVELS]
    mm = dc[dc.level == "mid"].pivot(index="signal", columns="family", values="dstar")
    kb = int((mm["kalman"] < mm["butter"]).sum())
    L += ["", "## 4. Version B 결론", "",
          f"1. 잡음이 있을 때 **칼만 고정지연이 가장 짧은 대기로 사후 수준**: 칼만 d* 중앙값 = 낮음 {km[0]:.0f} / 중간 {km[1]:.0f} / 높음 {km[2]:.0f} ms.",
          f"2. Butterworth도 {bwm[0]:.0f}–{bwm[2]:.0f} ms에 도달한다 (공통 기준, 도달 {min(bwn)}–{max(bwn)}/{N}). 중간 잡음에서 칼만이 Butterworth보다 짧은 신호 {kb}/{N}.",
          f"3. 1€는 공통 기준으로 {min(oen)}–{max(oen)}/{N}만 도달하지만 자기 사후 기준으로는 {oeo[0]:.0f}–{oeo[2]:.0f} ms → 1€의 사후 처리 자체가 덜 정확하다 (적응형이라 잡음을 덜 지움).",
          "4. 판정 기준을 ±5 %로 엄격히 하면 칼만 18 ms, Butterworth 13 ms로 순서가 바뀐다 → 칼만 우위는 '±10 % 이상' 허용에서 성립.",
          "5. 잡음이 커질수록 d*가 길어진다 → '얼마나 기다려야 하나'는 센서·환경 잡음에 달려 있다 (실제 측정 잡음으로 보정 필요).",
          "6. 한계: 잡음의 크기·모양은 가정이고, 참값이 영위상 Butterworth 파형이라 Butterworth형 평활에 유리할 수 있다."]
    with open(os.path.join(OUT, "REPORT_B.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))

    # 그림 B1: 잡음 수준별 d*
    plt.rcParams["axes.unicode_minus"] = False
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 4.2), sharey=True)
    for ax, d, title in ((axs[0], dc, "공통 기준 (세 계열 사후 최선)"), (axs[1], do, "계열별 자체 사후 기준")):
        for j, f in enumerate(FAM):
            for i, lv in enumerate(LEVELS):
                x = d[(d.level == lv) & (d.family == f)].dstar.values
                fin = np.isfinite(x); xpos = i + (j - 1) * 0.25
                ax.plot(np.full(fin.sum(), xpos) + np.random.default_rng(i * 3 + j).uniform(-.07, .07, fin.sum()), x[fin], "o",
                        color=COL[f], alpha=.6, ms=4, label=FAM[f] if i == 0 else None)
                if fin.any():
                    ax.hlines(np.median(x[fin]), xpos - .1, xpos + .1, color="k", lw=2)
                if (~fin).any():
                    ax.text(xpos, 52, f"×{(~fin).sum()}", color=COL[f], ha="center", fontsize=9)
        ax.set_xticks(range(3)); ax.set_xticklabels([LV_KO[l] for l in LEVELS]); ax.set_xlabel("주입 잡음 (백색 SD / 충격 진폭, deg/s)")
        ax.set_title(title, fontsize=12); ax.grid(alpha=.3, axis="y"); ax.set_ylim(0, 56)
    axs[0].set_ylabel("d* (ms)"); axs[0].legend(fontsize=9)
    fig.text(0.99, 0.01, "×n = 도달 못 한 신호 수", ha="right", fontsize=9, color="gray")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "figB1_dstar_levels.png"), dpi=200); plt.close(fig)
    # 그림 B2: 지연–오차 곡선 (중간 잡음)
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    env = mid.groupby(["signal", "seed", "family", "d"]).agg(rm=("rmse_aligned", "min")).reset_index()
    Dm = mid.loc[mid.groupby(["signal", "seed", "family", "d"]).rmse_aligned.idxmin()][["signal", "seed", "family", "d", "D_ms"]]
    env = env.merge(Dm, on=["signal", "seed", "family", "d"]).groupby(["family", "d"])[["D_ms", "rm"]].median().reset_index()
    for f in FAM:
        e = env[env.family == f].sort_values("d")
        ax.plot(e[e.d > 0].D_ms, e[e.d > 0].rm, "s-", color=COL[f], label=f"{FAM[f]} 고정지연")
        c = e[e.d == 0]
        ax.plot(c.D_ms, c.rm, "o", ms=11, mfc="white", mec=COL[f], mew=2.5, label=f"{FAM[f]} 실시간")
    offb = df[(df.level == "mid") & (df["mode"] == "offline")].groupby(["signal", "seed"]).rmse_aligned.min().median()
    ax.axhline(offb * 1.1, color="gray", ls="--"); ax.text(145, offb * 1.1 - .14, "사후 최선 +10 % (사후 수준 경계)", color="gray", fontsize=10, ha="right")
    ax.set(xlabel="실효 지연 D (ms)", ylabel="RMSE vs 참값 (deg/s)", xlim=(-2, 150), title="반합성 · 중간 잡음 (12 신호 × 난수 3, 중앙값)")
    ax.legend(fontsize=9, ncol=2); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "figB2_tradeoff_mid.png"), dpi=200); plt.close(fig)
    # 그림 B3: tol 민감도
    s = pd.DataFrame(sens)
    fig, ax = plt.subplots(figsize=(5, 3.6))
    for f in FAM:
        ss = s[s.family == f]; ax.plot(ss.tol * 100, ss.med, "o-", color=COL[f], label=FAM[f])
    ax.set(xlabel="허용 범위 (사후 최선 + %)", ylabel="d* 중앙값 (ms)", title="기준 민감도 (중간 잡음)"); ax.grid(alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "figB3_sensitivity.png"), dpi=200); plt.close(fig)


if __name__ == "__main__":
    main()
