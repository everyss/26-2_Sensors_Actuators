"""Version C — 안티앨리어싱(AAF) × 필터 시점(실시간 · 고정지연 · 사후) 조합.

12 신호(3명 × 2 · 4 km/h × 좌우)를 120 Hz → 30 Hz로 줄이는 세 경우:
  native  : 120 Hz 그대로 (Version A와 같음, 비교 기준)
  naive   : 그냥 솎아내기 (AAF 없음)
  aaf_rt  : 실시간 AAF(4차 Butterworth 인과, 새 나이퀴스트의 80 % = 12 Hz) 후 솎아내기 — 실제 로봇에서 가능한 것
  aaf_off : 사후 AAF(같은 필터 영위상) 후 솎아내기 — 실시간에선 불가능한 이상적 경우(상한)
각 경우에 Butterworth · 1€ · 칼만을 실시간 · 고정지연 · 사후로 적용.

기준(Version A common과 동일): 120 Hz 원 신호의 영위상 Butterworth(fc=10). HS 참값 = 발 IMU.
판정: 파형 RMSE ≤ 0.30 × (120 Hz 원신호 RMSE) 그리고 HS 지터 ≤ 120 Hz 기준 지터 × 1.1 + 1 ms.
지연 = HS 시점 중앙값, 120 Hz 영위상 기준 대비 (AAF 지연 포함, 전체 지연).

  python study_C.py metrics
  python study_C.py report
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import signal as sg

import filters as F
import logio
import analyze as AN
import study_A as A

OUT = os.path.join(A.ROOT, "results", "C_aaf")
FACTOR = 4
FC = 10.0
CASES = ("native", "naive", "aaf_rt", "aaf_off")
CASE_KO = {"native": "120 Hz 그대로", "naive": "30 Hz, AAF 없음", "aaf_rt": "30 Hz, 실시간 AAF", "aaf_off": "30 Hz, 사후 AAF(이상적)"}


def _one(sig):
    d, meta, fs = logio.load(sig["path"])
    x = d["w"]
    hs_true = logio.events(d, 1)
    T = d["t"][-1]
    hs_true = hs_true[(hs_true > 2) & (hs_true < T - 2)]
    ref = F.butter_offline(x, FC, fs)
    ev_ref = F.detect_events(ref, fs)
    b_hs = AN._bias(ev_ref["hs"] / fs, hs_true)
    err_ref = AN._aligned_err(ev_ref["hs"] / fs, hs_true + b_hs)
    ref_hs_t = np.median(err_ref[np.isfinite(err_ref)])
    ref_jit = AN._rsd(err_ref) * 1000
    raw_rm = F.delay_and_rmse(x, ref, fs)[1]

    fs2 = fs / FACTOR
    b, a = sg.butter(4, 0.8 * fs2 / 2, fs=fs)
    inputs = {
        "native": (x, fs, ref),
        "naive": (x[::FACTOR], fs2, ref[::FACTOR]),
        "aaf_rt": (sg.lfilter(b, a, x, zi=sg.lfilter_zi(b, a) * x[0])[0][::FACTOR], fs2, ref[::FACTOR]),
        "aaf_off": (sg.filtfilt(b, a, x)[::FACTOR], fs2, ref[::FACTOR]),
    }
    rows = []
    for case, (xi, fsi, refi) in inputs.items():
        q = F.kalman_q_for_cutoff(FC, fsi, 1.0, "rts")
        dl = AN.d_list_for(fsi)
        res = F.run_all(xi, fsi, FC, dl, (8.0, 0.01, 10.0), q, 1.0)
        res.append(dict(family="raw", timing="raw", d=0, y=xi.copy(), name="raw"))
        for r in res:
            ev = F.detect_events(r["y"], fsi)
            err = AN._aligned_err(ev["hs"] / fsi, hs_true + b_hs)
            D, rm, _ = F.delay_and_rmse(r["y"], refi, fsi)
            rows.append(dict(signal=sig["signal"], subject=sig["subject"], speed=sig["speed"], case=case, fs=fsi,
                             family=r["family"], timing=r["timing"], d=r["d"] if r["d"] is not None else -1,
                             wait_ms=(r["d"] or 0) * 1000 / fsi if r["timing"] == "fixed-lag" else 0.0,
                             name=r["name"], lat=(np.nanmedian(err) - ref_hs_t) * 1000, jit=AN._rsd(err) * 1000,
                             rmse=rm, raw120_rmse=raw_rm, ref_jit=ref_jit, n_hs=int(np.isfinite(err).sum()),
                             n_true=len(hs_true)))
    return rows


def cmd_metrics():
    os.makedirs(OUT, exist_ok=True)
    sigs = [s for s in A.signals() if s["speed"] in A.MAIN_SPEEDS]
    with Pool(4) as p:
        rows = [r for rr in p.imap_unordered(_one, sigs) for r in rr]
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "metrics.csv"), index=False)
    print("saved", len(df), "rows,", df.signal.nunique(), "signals")


def ok_mask(df, wtol=0.30, tol=0.10):
    return (df.rmse <= wtol * df.raw120_rmse) & (df.jit <= df.ref_jit * (1 + tol) + 1.0) & np.isfinite(df.lat)


def cmd_report():
    df = pd.read_csv(os.path.join(OUT, "metrics.csv"))
    df["ok"] = ok_mask(df)
    L = ["# Version C — 안티앨리어싱 × 필터 시점 (12 신호, 120 Hz → 30 Hz)", "",
         "- 기준 = 120 Hz 원 신호의 영위상 Butterworth 10 Hz. 지연 = HS 시점 중앙값(기준 대비, AAF 지연 포함).",
         "- 판정 = 파형 RMSE ≤ 0.30 × 120 Hz 원신호 RMSE 그리고 HS 지터 ≤ 기준 지터 × 1.1 + 1 ms (Version A와 같음).", ""]
    # 1. d*
    L += ["## 1. 사후 수준에 드는 최소 지연 d* (중앙값 [사분위], 도달 신호 수)", "",
          "| 경우 | Butterworth | 1€ | 칼만 |", "|---|---|---|---|"]
    best = {}
    for case in CASES:
        cells = []
        for fam in ("Butterworth", "1euro", "Kalman"):
            g = df[(df.case == case) & (df.family == fam) & df.timing.isin(["causal", "fixed-lag"])]
            vals, names = [], []
            for sig, gs in g.groupby("signal"):
                ok = gs[gs.ok]
                if len(ok):
                    r = ok.loc[ok.lat.idxmin()]; vals.append(max(r.lat, 0)); names.append(r["name"])
                else:
                    vals.append(np.inf)
            best[(case, fam)] = (np.array(vals), names)
            v = np.array(vals); fin = np.isfinite(v)
            if fin.sum() == 0:
                cells.append(f"못 듦 (0/{len(v)})")
            else:
                top = pd.Series(names).value_counts().index[0]
                cells.append(f"{np.median(v[fin]):.0f} ms [{np.percentile(v[fin], 25):.0f}–{np.percentile(v[fin], 75):.0f}] "
                             f"({fin.sum()}/{len(v)}; 주로 {top})")
        L.append(f"| {CASE_KO[case]} | " + " | ".join(cells) + " |")
    # 2. 대표 구성별 중앙값
    L += ["", "## 2. 대표 구성별 중앙값 (12 신호)", "",
          "| 경우 | 구성 | 기다림 (ms) | 전체 지연 HS (ms) | RMSE (deg/s) | RMSE 한계 | HS 지터 (ms) | 지터 한계 | 사후 수준 신호 수 |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    pick = lambda case: (["raw", "BW causal fc=10", "KF", "1€ causal"] +
                         (["FIR fixed-lag d=2", "KF fixed-lag d=1", "KF fixed-lag d=2", "1€ fwd-bwd lag d=2"] if case == "native"
                          else ["FIR fixed-lag d=1", "KF fixed-lag d=1", "1€ fwd-bwd lag d=1"]) +
                         ["BW zero-phase", "RTS", "1€ fwd-bwd"])
    for case in CASES:
        g = df[df.case == case]
        for nm in pick(case):
            s = g[g.name == nm]
            if s.empty:
                continue
            L.append(f"| {CASE_KO[case]} | {nm} | {s.wait_ms.median():.0f} | {s.lat.median():.0f} | {s.rmse.median():.2f} | "
                     f"{(0.3 * s.raw120_rmse).median():.2f} | {s.jit.median():.1f} | {(s.ref_jit * 1.1 + 1).median():.1f} | "
                     f"{int(s.ok.sum())}/{len(s)} |")
    with open(os.path.join(OUT, "REPORT_C.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"metrics": cmd_metrics, "report": cmd_report}[sys.argv[1]]()
