"""Version A — 실제 DOT 자료만으로 지연–정확도 연구 (잡음 주입 없음).

본 분석 12 신호 = 3명 × 2속도(SLOW 2 km/h · FAST 4 km/h) × 좌우. S03 NORM(3 km/h)은 영상 검증용이라 본 분석에서 뺀다
(metrics.csv에는 남아 있음). 참값 = 발 IMU HS (영상 검증 정의).

  python study_A.py metrics   # 신호 × fc × 구성별 지표 → results/A_real/metrics.csv  (4코어 병렬, 수 분)
  python study_A.py report    # d* (공통 기준 / 계열별 자체 사후 기준), 민감도, 통계, 그림 → results/A_real/

d* 판정 (구성 = 실시간 인과 또는 고정지연):
  사후 수준 ⇔ (1) 파형 RMSE(기준 대비) ≤ wtol × 원신호 RMSE(같은 기준 대비)
             (2) HS 지터(참값 대비, 강건 SD) ≤ 기준 처리의 지터 × (1+tol) + 1 ms
  기준: common = 영위상 Butterworth(fc),  own = 그 계열의 사후 처리(BW 영위상 / 1€ 전후방 / RTS)
  d* = 사후 수준인 구성 중 최소 실효 지연 (HS 시점 중앙값, 영위상 Butterworth 대비)
"""
import glob
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

import filters as F
import logio
import analyze as AN

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "A_real")
FCS = [6.0, 8.0, 10.0, 12.0]
FAM_OFF = {"Butterworth": "BW zero-phase", "1euro": "1€ fwd-bwd", "Kalman": "RTS"}
FAM_KO = {"Butterworth": "Butterworth", "1euro": "1€", "Kalman": "칼만"}
COL = {"Butterworth": "#1f5fad", "1euro": "#d9572b", "Kalman": "#2e8b57"}
MAIN_SPEEDS = ("SLOW", "FAST")   # 3명 모두 걸은 속도 (2 · 4 km/h). NORM(3 km/h)은 S03 영상 검증 기록


def signals():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "results", "live", "*", "prepared", "*.csv"))):
        b = os.path.basename(f)[:-4]
        s, rest = b.split("_", 1)
        cond, side = rest.rsplit("_", 1)
        speed = "SLOW" if "SLOW" in cond else "NORM" if "NORM" in cond else "FAST"
        out.append(dict(path=f, signal=b, subject=s, speed=speed, side=side))
    return out


def _metrics_one(args):
    sig, fc = args
    d, meta, fs = logio.load(sig["path"])
    x = d["w"]
    hs_true = logio.events(d, 1)
    T = d["t"][-1]
    hs_true = hs_true[(hs_true > 2) & (hs_true < T - 2)]
    q = F.kalman_q_for_cutoff(fc, fs, 1.0, "rts")
    res = F.run_all(x, fs, fc, AN.d_list_for(fs), (8.0, 0.01, 10.0), q, 1.0)
    res.append(dict(family="raw", timing="raw", d=0, y=x.copy(), name="raw"))
    by = {r["name"]: r for r in res}
    ref = by["BW zero-phase"]["y"]
    ev_ref = F.detect_events(ref, fs)
    b_hs = AN._bias(ev_ref["hs"] / fs, hs_true)
    ref_hs_t = np.median(AN._aligned_err(ev_ref["hs"] / fs, hs_true + b_hs))
    rows = []
    for r in res:
        ev = F.detect_events(r["y"], fs)
        err = AN._aligned_err(ev["hs"] / fs, hs_true + b_hs)
        row = dict(signal=sig["signal"], subject=sig["subject"], speed=sig["speed"], side=sig["side"], fc=fc,
                   family=r["family"], timing=r["timing"], d=r["d"] if r["d"] is not None else -1, name=r["name"],
                   lat=(np.nanmedian(err) - ref_hs_t) * 1000, jit=AN._rsd(err) * 1000,
                   n_hs=int(np.isfinite(err).sum()), n_true=len(hs_true))
        D, rm, _ = F.delay_and_rmse(r["y"], ref, fs)
        row.update(D_common=D, rmse_common=rm)
        for fam, offn in FAM_OFF.items():
            D2, rm2, _ = F.delay_and_rmse(r["y"], by[offn]["y"], fs)
            row[f"rmse_own_{fam}"] = rm2
        rows.append(row)
    return rows


def cmd_metrics():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(s, fc) for s in signals() for fc in FCS]
    print(f"{len(signals())} 신호 × {len(FCS)} fc = {len(jobs)} 작업")
    with Pool(4) as p:
        allrows = [row for rows in p.imap_unordered(_metrics_one, jobs) for row in rows]
    df = pd.DataFrame(allrows)
    df.to_csv(os.path.join(OUT, "metrics.csv"), index=False)
    print("saved", os.path.join(OUT, "metrics.csv"), len(df))


# ----------------------------------------------------------------------------- 판정
def dstar_table(df, mode="common", wtol=0.30, tol=0.10, fc=10.0):
    """신호 × 계열별 d*. 반환 DataFrame(signal, subject, speed, family, dstar, name)."""
    g = df[df.fc == fc]
    out = []
    for sig, gs in g.groupby("signal"):
        idx = {n: r for n, r in gs.set_index("name").iterrows()}
        for fam in FAM_OFF:
            refname = "BW zero-phase" if mode == "common" else FAM_OFF[fam]
            rcol = "rmse_common" if mode == "common" else f"rmse_own_{fam}"
            raw_rm = idx["raw"][rcol]
            ref_jit = idx[refname]["jit"]
            cand = gs[(gs.family == fam) & gs.timing.isin(["causal", "fixed-lag"])]
            ok = cand[(cand[rcol] <= wtol * raw_rm) & (cand.jit <= ref_jit * (1 + tol) + 1.0) & np.isfinite(cand.lat)]
            if len(ok):
                r = ok.loc[ok.lat.idxmin()]
                out.append(dict(signal=sig, subject=gs.subject.iloc[0], speed=gs.speed.iloc[0], family=fam,
                                dstar=max(r.lat, 0.0), name=r["name"]))
            else:
                out.append(dict(signal=sig, subject=gs.subject.iloc[0], speed=gs.speed.iloc[0], family=fam,
                                dstar=np.inf, name=""))
    return pd.DataFrame(out)


def summarize(dt):
    rows = []
    for fam in FAM_OFF:
        x = dt[dt.family == fam].dstar.values
        fin = np.isfinite(x)
        rows.append(dict(family=fam, reached=f"{fin.sum()}/{len(x)}",
                         median=np.median(x[fin]) if fin.any() else np.inf,
                         q1=np.percentile(x[fin], 25) if fin.any() else np.nan,
                         q3=np.percentile(x[fin], 75) if fin.any() else np.nan))
    return pd.DataFrame(rows)


def fmt_sum(s):
    r = []
    for _, x in s.iterrows():
        if np.isfinite(x["median"]):
            r.append(f"{FAM_KO[x.family]} {x['median']:.0f} ms [{x.q1:.0f}–{x.q3:.0f}] ({x.reached})")
        else:
            r.append(f"{FAM_KO[x.family]} 도달 못 함 ({x.reached})")
    return " · ".join(r)


# ----------------------------------------------------------------------------- 보고
def cmd_report():
    df = pd.read_csv(os.path.join(OUT, "metrics.csv"))
    df = df[df.speed.isin(MAIN_SPEEDS)]
    L = ["# Version A — 실제 DOT 자료 (잡음 주입 없음)", "",
         f"- 신호 {df.signal.nunique()}개 (피험자 {df.subject.nunique()}명), 120 Hz, 참값 = 같은 다리 발 IMU HS (스윙 뒤 0 교차, 영상 검증 +17 ± 4 ms)",
         "- 사후 수준: 파형 RMSE ≤ 0.30 × 원신호 RMSE (같은 기준 대비) 이고 HS 지터 ≤ 기준 지터 × 1.1 + 1 ms",
         "- d* = 사후 수준인 실시간 구성의 최소 실효 지연 (HS 시점, 영위상 Butterworth 대비). 중앙값 [사분위] (도달 신호 수)", ""]

    # 1. 주 결과: 공통 기준 vs 자체 기준
    L += ["## 1. d* — 공통 기준 vs 계열별 자체 사후 기준 (fc = 10 Hz)", "",
          "| 기준 | d* |", "|---|---|"]
    dts = {}
    for mode, lab in (("common", "공통: 영위상 Butterworth"), ("own", "계열별 자체 사후 (BW 영위상 / 1€ 전후방 / RTS)")):
        dts[mode] = dstar_table(df, mode)
        L.append(f"| {lab} | {fmt_sum(summarize(dts[mode]))} |")
    L += ["", "신호별 (공통 / 자체):", "", "| 신호 | Butterworth | 1€ | 칼만 |", "|---|---|---|---|"]
    for sig in sorted(df.signal.unique()):
        cells = []
        for fam in FAM_OFF:
            a = dts["common"].query("signal == @sig and family == @fam").dstar.iloc[0]
            b = dts["own"].query("signal == @sig and family == @fam").dstar.iloc[0]
            f_ = lambda v: "—" if not np.isfinite(v) else f"{v:.0f}"
            cells.append(f"{f_(a)} / {f_(b)}")
        L.append(f"| {sig} | " + " | ".join(cells) + " |")

    # 2. 민감도
    L += ["", "## 2. 민감도", "", "### 2-1. 차단 주파수 fc (공통 기준, wtol 0.30)", "", "| fc | d* |", "|---|---|"]
    for fc in FCS:
        L.append(f"| {fc:g} Hz | {fmt_sum(summarize(dstar_table(df, 'common', fc=fc)))} |")
    L += ["", "### 2-2. 판정 기준 wtol (fc 10 Hz)", "", "| wtol | 공통 기준 | 자체 기준 |", "|---|---|---|"]
    sens = []
    for w in (0.2, 0.3, 0.4, 0.5):
        a = summarize(dstar_table(df, "common", wtol=w)); b = summarize(dstar_table(df, "own", wtol=w))
        L.append(f"| {w:.1f} | {fmt_sum(a)} | {fmt_sum(b)} |")
        for mode, s in (("common", a), ("own", b)):
            for _, x in s.iterrows():
                sens.append(dict(wtol=w, mode=mode, family=x.family, median=x["median"]))
    L += ["", "### 2-3. 속도별 (공통 기준, fc 10 Hz)", "", "| 속도 | d* |", "|---|---|"]
    for sp in ("SLOW", "NORM", "FAST"):
        sub = dts["common"][dts["common"].speed == sp]
        if len(sub):
            L.append(f"| {sp} ({sub.signal.nunique()} 신호) | {fmt_sum(summarize(sub))} |")
    L += ["", "### 2-4. 피험자별 (공통 기준)", "", "| 피험자 | d* |", "|---|---|"]
    for s in sorted(df.subject.unique()):
        L.append(f"| {s} | {fmt_sum(summarize(dts['common'][dts['common'].subject == s]))} |")

    # 3. 통계 (3명 묶음)
    g = df[df.fc == 10.0]
    L += ["", "## 3. 통계 — 3명 묶음", "",
          f"반복 단위 = 신호 {df.signal.nunique()}개(피험자·속도·다리). 피험자 수준 결과는 피험자별 평균 3개로 따로 보고 (n = 3이라 검정 없이 방향만).", ""]
    # 3-1 같은 대기 시간(d=2, 17 ms)에서 계열 비교
    def val(name, col):
        return g[g.name == name].set_index("signal")[col].sort_index()
    pairs = {"Butterworth": "FIR fixed-lag d=2", "1euro": "1€ fwd-bwd lag d=2", "Kalman": "KF fixed-lag d=2"}
    M = pd.concat({FAM_KO[k]: val(v, "rmse_common") for k, v in pairs.items()}, axis=1).dropna()
    fr = stats.friedmanchisquare(*[M[c] for c in M.columns])
    L += ["### 3-1. 같은 대기 시간(고정지연 d = 2, 16.7 ms)에서 파형 RMSE (공통 기준)", "",
          "| 계열 | 중앙값 [사분위] (deg/s) |", "|---|---|"]
    for c in M.columns:
        L.append(f"| {c} | {M[c].median():.2f} [{M[c].quantile(.25):.2f}–{M[c].quantile(.75):.2f}] |")
    L.append(f"\n- Friedman χ² = {fr.statistic:.1f}, p = {fr.pvalue:.2g} (n = {len(M)} 신호)")
    cmp_ = [("칼만", "Butterworth"), ("칼만", "1€"), ("Butterworth", "1€")]
    ps = [(a, b, stats.wilcoxon(M[a], M[b]).pvalue) for a, b in cmp_]
    ps_sorted = sorted(ps, key=lambda x: x[2])
    for i, (a, b, p) in enumerate(ps_sorted):
        L.append(f"- {a} vs {b}: Wilcoxon p = {p:.2g}, Holm p = {min(1, p * (len(ps) - i)):.2g}, "
                 f"{a}{'이' if a == '칼만' else '가'} 더 작은 신호 {int((M[a] < M[b]).sum())}/{len(M)}")
    # 3-2 실시간 인과 vs 고정지연 d=2 vs 사후: HS 지연
    L += ["", "### 3-2. 처리 시점별 HS 실효 지연 (칼만, ms)", "", "| 처리 | 중앙값 [사분위] |", "|---|---|"]
    for nm, lab in (("KF", "실시간 칼만"), ("KF fixed-lag d=2", "고정지연 칼만 d=2"), ("BW causal fc=10", "실시간 Butterworth"), ("RTS", "사후 RTS")):
        v = val(nm, "lat")
        L.append(f"| {lab} | {v.median():.1f} [{v.quantile(.25):.1f}–{v.quantile(.75):.1f}] |")
    # 3-3 피험자 수준
    L += ["", "### 3-3. 피험자 수준 (신호 평균)", "",
          "| 피험자 | 칼만 d* 중앙값 (ms, 도달) | d=2 RMSE 칼만 / BW / 1€ (deg/s) | 실시간 BW 지연 (ms) |", "|---|---:|---|---:|"]
    for s in sorted(df.subject.unique()):
        ds = dts["common"].query("subject == @s and family == 'Kalman'").dstar
        ms = M.loc[[i for i in M.index if f"{s}_" in i]].mean()
        bl = val("BW causal fc=10", "lat"); bl = bl[[i for i in bl.index if f"{s}_" in i]].mean()
        dsf = ds[np.isfinite(ds)]
        L.append(f"| {s} | {dsf.median():.1f} ({len(dsf)}/{len(ds)}) | {ms['칼만']:.2f} / {ms['Butterworth']:.2f} / {ms['1€']:.2f} | {bl:.1f} |")

    # 4. 결론
    sc, so = summarize(dts["common"]), summarize(dts["own"])
    L += ["", "## 4. Version A 결론", "",
          f"1. 실제 자료에서 **칼만 고정지연은 d = 2 표본(약 17 ms 대기)이면 사후 수준**: 공통 기준 {fmt_sum(sc.iloc[[2]])}.",
          f"2. 계열별 자체 사후 기준으로 바꾸면: {fmt_sum(so)}.",
          "3. 같은 대기 시간에서 칼만의 파형 오차가 가장 작다 (3-1). 실시간 Butterworth는 약 24 ms 늦으면서 사후 수준에 못 든다.",
          "4. Butterworth 계열의 고정지연 구현(선형위상 FIR)은 영위상 Butterworth와 주파수 응답이 달라 wtol 0.3에서는 못 들고, 0.4면 35 ms, 0.5면 27 ms.",
          f"5. 1€는 공통 기준으로는 못 들지만 자기 사후(전후방) 기준으로는 {fmt_sum(so.iloc[[1]])} → '1€가 나쁘다'기보다 '영위상 Butterworth와 모양이 다르다'.",
          "6. 칼만 d*는 fc(6–12 Hz) · 속도 · 피험자에 걸쳐 18–26 ms, wtol을 0.2로 엄격히 하면 50 ms."]
    with open(os.path.join(OUT, "REPORT_A.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    figures(df, dts, sens)


def figures(df, dts, sens):
    plt.rcParams.update({"font.size": 12})
    AN.plt.rcParams.get("font.family")
    plt.rcParams["font.family"] = AN.plt.rcParams["font.family"]
    plt.rcParams["axes.unicode_minus"] = False
    g = df[df.fc == 10.0]
    # 그림 A1: 지연–오차 곡선 (신호 중앙값)
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for fam in FAM_OFF:
        sub = g[(g.family == fam) & (g.timing == "fixed-lag")]
        cur = sub.groupby("d")[["lat", "rmse_common"]].median().sort_index()
        ax.plot(cur.lat, cur.rmse_common, "s-", color=COL[fam], label=f"{FAM_KO[fam]} 고정지연")
        c = g[(g.family == fam) & (g.timing == "causal")][["lat", "rmse_common"]].median()
        ax.plot(c.lat, c.rmse_common, "o", ms=11, mfc="white", mec=COL[fam], mew=2.5, label=f"{FAM_KO[fam]} 실시간")
    rawm = g[g.name == "raw"].rmse_common.median()
    ax.axhline(0.3 * rawm, color="gray", ls="--", lw=1.2); ax.text(70, 0.3 * rawm + 0.08, "사후 수준 경계", color="gray", fontsize=10)
    ax.axvline(dts["common"].query("family == 'Kalman'").dstar.median(), color=COL["Kalman"], ls=":", lw=1.5)
    ax.set(xlabel="실효 지연 (ms, 사후 대비)", ylabel="파형 오차 (deg/s, 사후 대비)", xlim=(-2, 105))
    ax.set_title(f"실제 보행 {df[df.speed.isin(MAIN_SPEEDS)].signal.nunique()} 신호 (중앙값)"); ax.legend(fontsize=9, ncol=2); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "figA1_tradeoff.png"), dpi=200); plt.close(fig)
    # 그림 A2: 신호별 d* (공통 / 자체)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    for ax, mode, title in ((axs[0], "common", "공통 기준 (영위상 BW)"), (axs[1], "own", "계열별 자체 사후 기준")):
        dt = dts[mode]
        for i, fam in enumerate(FAM_OFF):
            x = dt[dt.family == fam].dstar.values
            fin = np.isfinite(x)
            jit = np.random.default_rng(i).uniform(-0.15, 0.15, len(x))
            ax.plot(i + jit[fin], x[fin], "o", color=COL[fam], alpha=.8)
            ax.plot(i + jit[~fin], np.full((~fin).sum(), 115), "x", color=COL[fam], alpha=.8)
            if fin.any():
                ax.hlines(np.median(x[fin]), i - .3, i + .3, color="k", lw=2)
        ax.set_xticks(range(3)); ax.set_xticklabels([FAM_KO[f] for f in FAM_OFF])
        ax.axhline(110, color="gray", lw=.8); ax.text(2.45, 112, "도달 못 함 (×)", fontsize=9, ha="right", color="gray")
        ax.set_title(title, fontsize=12); ax.grid(alpha=.3, axis="y"); ax.set_ylim(-5, 122)
    axs[0].set_ylabel("d* (ms)")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "figA2_dstar.png"), dpi=200); plt.close(fig)
    # 그림 A3: 민감도 (fc, wtol)
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
    for fam in FAM_OFF:
        ys = [summarize(dstar_table(df, "common", fc=fc)).set_index("family").loc[fam, "median"] for fc in FCS]
        axs[0].plot(FCS, [y if np.isfinite(y) else np.nan for y in ys], "o-", color=COL[fam], label=FAM_KO[fam])
        s = pd.DataFrame(sens); s = s[(s["mode"] == "own") & (s.family == fam)]
        axs[1].plot(s.wtol, s["median"].replace(np.inf, np.nan), "o-", color=COL[fam], label=FAM_KO[fam])
    axs[0].set(xlabel="차단 주파수 fc (Hz)", ylabel="d* 중앙값 (ms)", title="fc 민감도 (공통 기준)")
    axs[1].set(xlabel="판정 기준 wtol", ylabel="d* 중앙값 (ms)", title="기준 민감도 (자체 사후)")
    for a in axs:
        a.grid(alpha=.3); a.legend(fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "figA3_sensitivity.png"), dpi=200); plt.close(fig)
    print("figures saved")


if __name__ == "__main__":
    {"metrics": cmd_metrics, "report": cmd_report}[sys.argv[1]]()
