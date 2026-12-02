"""허용 지연 d 에 따른 필터 지연–정확도 곡선 (정강이 자이로 시상면 1 채널).

  합성 (참값 있음, 가설 · 방법 확인):
    python latency_study.py --synth
  인체 보행 (DOT 녹화 폴더):
    python latency_study.py data\\live\\1201\\dot [--only WALK] [--events 영상판독.csv]

참값:
  --synth          깨끗한 신호 · 이벤트를 알고 있음
  인체 + --events  영상 (100 Hz 이상) 에서 판독한 HS · TO 가 참값 (CSV: trial,side,event,time_s; time_s 는 IMU 시각)
  인체 + --inject  반합성: 실제 보행 파형 (영위상 버터워스) 을 참값으로 두고 잡음 + 착지 충격을 더함
                   (low / mid / high). 이벤트 참값 = 참값 파형의 이벤트 → 필터 때문에 생긴 오차만 잰다
  인체만           파형 기준 = Winter fc 의 영위상 버터워스, 이벤트 기준 = 그 기준 파형의 이벤트
                   (※ 이 경우 버터워스 사후는 기준과 같아 오차 0 → 계열 비교는 RMSE_own · 이벤트 지터로)

결과 (out): curves.csv (모든 계열 · 파라미터 · d), envelope.csv (d 별 계열 최적), summary.md, fig_*.png
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from imufilt import io_dot, latency, sig1d  # noqa: E402

D_SAMPLES = [0, 1, 2, 3, 4, 6, 8, 12, 16, 24, None]
FAMILY_KO = {"butter": "Butterworth", "oneeuro": "1€", "kalman": "Kalman"}
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params", "shank_template.npy")


def grids(fs, fc_w, noise_sd):
    fcs = sorted({round(fc_w, 1), 4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 18.0, 21.0, 25.0})
    return {
        "butter": [{"fc": f} for f in fcs if f < fs / 2 * 0.9],
        "oneeuro": [{"min_cutoff": m, "beta": b, "d_cutoff": 1.0}
                    for m in (0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0) for b in (0.0, 0.0005, 0.002, 0.005, 0.02)],
        "kalman": [{"q": q, "r": max(noise_sd, 0.5)} for q in (1e4, 1e5, 1e6, 3e6, 1e7, 3e7, 1e8, 3e8, 1e9)],
    }


def study_signal(name, x, ref, ev_truth, fs, ref_kind, args):
    fc_w, fcs, R, a = sig1d.winter_fc(x, fs)
    G = grids(fs, fc_w, a)
    rows = []
    thr = 0.5 * np.percentile(ref, 99)
    for fam, plist in G.items():
        for p in plist:
            outs = sig1d.run_all_d(fam, x, fs, p, D_SAMPLES)
            off = outs[None]
            for d in D_SAMPLES:
                r = latency.evaluate(outs[d], d, ref, fs, ev_truth, own_off=off, thr=thr)
                rows.append({"signal": name, "ref": ref_kind, "family": fam,
                             "mode": "offline" if d is None else ("causal" if d == 0 else "fixed_lag"),
                             "d": np.inf if d is None else d,
                             "d_ms": np.inf if d is None else 1000 * d / fs,
                             "params": json.dumps(p), **r})
    print(f"  {name}: Winter fc = {fc_w:.1f} Hz (잡음 ≈ {a:.1f} deg/s), {len(rows)} 조합")
    return rows, {"winter_fc": fc_w, "noise_sd": a, "fcs": fcs.tolist(), "R": R.tolist()}


def envelope(df):
    """신호 · 계열 · d 마다 RMSE_aligned 최소 파라미터 → 신호 평균."""
    best = df.loc[df.groupby(["signal", "family", "d"])["rmse_aligned"].idxmin()]
    cols = [c for c in best.columns if c.endswith(("_ms", "_aligned", "_nominal", "_offline"))]
    env = best.groupby(["family", "d"])[cols].mean().reset_index()
    env["params_mode"] = best.groupby(["family", "d"])["params"].agg(lambda s: s.mode().iloc[0]).values
    return env


def d_star(df, env, tol, tol_abs):
    """사후 기준선 = 모든 계열 사후 중 최선 RMSE. 계열마다 (실시간 구성 중) RMSE ≤ 기준선 (1+tol) + tol_abs 를
    만족하는 것의 최소 실효 지연 D (ms). 명목 d 가 아니라 D 로 재야 인과 IIR 의 위상 지연도 포함된다."""
    base = env[np.isinf(env["d"])]["rmse_aligned"].min()
    thr = base * (1 + tol) + tol_abs
    m = df[~np.isinf(df["d"])].groupby(["family", "params", "d"])[["rmse_aligned", "D_ms"]].mean().reset_index()
    out = {}
    for fam, g in m.groupby("family"):
        ok = g[g["rmse_aligned"] <= thr]
        out[fam] = (float(ok["D_ms"].min()), ok.loc[ok["D_ms"].idxmin()]) if len(ok) else (np.inf, None)
    return out, base, thr


def costs(x, fs):
    r = {}
    for k, f in {"butter (2차 IIR)": lambda: sig1d.butter_causal_stream(x, fs, 8),
                 "1€": lambda: sig1d.one_euro(x, fs, 2.0, 0.002),
                 "Kalman (등속)": lambda: sig1d.kalman(x, fs, 1e6, 5.0)}.items():
        t0 = time.perf_counter()
        f()
        r[k] = 1e6 * (time.perf_counter() - t0) / len(x)
    return r


# 잡음 수준: (백색 잡음 SD deg/s, 착지 충격 진폭 deg/s). mid = 합성 실험과 같은 값
NOISE_LEVELS = {"low": (2.0, 30.0), "mid": (5.0, 80.0), "high": (10.0, 150.0)}


def inject_all(sigs, level, seed=0):
    sd, imp = NOISE_LEVELS[level]
    out = []
    for k, (name, x, ref, ev, fs, kind) in enumerate(sigs):
        y = latency.inject_noise(ref, fs, ev["HS"], sd, imp, seed=seed + k)
        out.append((name, y, ref, latency.detect_events(ref, fs), fs,
                    f"semi-synthetic [{level}]: real gait waveform as truth + white noise {sd:g} deg/s "
                    f"+ heel-strike impact {imp:g} deg/s (30 Hz, tau 30 ms, at foot-IMU HS)"))
    return out


def load_events(path):
    ev = pd.read_csv(path)
    ev.columns = [c.strip().lower() for c in ev.columns]
    return ev


def human_signals(args):
    found = {}
    for fo in args.folder:                 # 폴더 여러 개 (날짜가 다른 피험자를 한 번에)
        found.update(io_dot.find_trials(fo))
    if args.only:
        found = {c: v for c, v in found.items() if any(o.upper() in c.upper() for o in args.only)}
    use_foot = args.events == "foot"
    vid = load_events(args.events) if (args.events and not use_foot) else None
    sigs = []
    for cond, paths in sorted(found.items()):
        for side in args.sides:
            p = paths.get(f"{side}_SHK")
            if p is None:
                continue
            tr = io_dot.read_csv(p)
            ft = None
            if use_foot:
                if f"{side}_FT" not in paths:
                    print(f"  {cond} {side}: 발 센서 없음, 건너뜀")
                    continue
                pair = {"SHK": tr, "FT": io_dot.read_csv(paths[f"{side}_FT"])}
                io_dot.align_common(pair)
                tr, ft = pair["SHK"], pair["FT"]
            fs = tr.fs
            x = latency.sagittal(tr.gyr, fs)
            fc, *_ = sig1d.winter_fc(x, fs)
            ref = sig1d.butter_zero_phase(x, fs, fc)
            if np.percentile(ref, 99) < 100:       # 걷기가 아님 (정지 · 책상)
                print(f"  {cond} {side}: 걷기 신호 아님, 건너뜀")
                continue
            if ft is not None:
                ev = latency.foot_events(ft.gyr, fs, ref)
                ev["MSW"] = latency.detect_events(ref, fs)["MSW"]
                kind = "foot IMU events (HS zero-crossing, TO push-off) + zero-phase Butterworth waveform"
            elif vid is not None:
                v = vid[(vid["trial"].astype(str).str.upper() == cond.upper()) & (vid["side"].str.upper() == side)]
                ev = {k: np.sort(v[v["event"].str.upper() == k]["time_s"].values * fs) for k in ("HS", "TO")}
                ev["MSW"] = latency.detect_events(ref, fs)["MSW"]
                kind = "video"
            else:
                ev = latency.detect_events(ref, fs)
                kind = f"zero-phase Butterworth {fc:.1f} Hz"
            sigs.append((f"{cond}_{side}", x, ref, ev, fs, kind))
    return sigs


def plots(df, env, info, sigs, out, fs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"butter": "#1f77b4", "oneeuro": "#ff7f0e", "kalman": "#2ca02c"}
    # 1) 지연–정확도
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    for fam, g in df.groupby("family"):
        rt = g[~np.isinf(g["d"])]
        ax[0].scatter(rt["D_ms"], rt["rmse_aligned"], s=5, alpha=.15, color=col[fam])
    for fam, g in env.groupby("family"):
        rt = g[~np.isinf(g["d"])].sort_values("d")
        ax[0].plot(rt["D_ms"], rt["rmse_aligned"], "o-", color=col[fam], label=FAMILY_KO[fam])
        off = g[np.isinf(g["d"])]["rmse_aligned"].values[0]
        ax[0].axhline(off, color=col[fam], ls="--", lw=1)
        ax[1].plot(rt["d_ms"], rt["rmse_nominal"], "o-", color=col[fam], label=FAMILY_KO[fam])
        ax[1].axhline(g[np.isinf(g["d"])]["rmse_nominal"].values[0], color=col[fam], ls="--", lw=1)
    base = env[np.isinf(env["d"])]["rmse_aligned"].min()
    ax[0].set_ylim(0, max(4 * base, env["rmse_aligned"].max() * 1.2))
    ax[0].set_xlabel("Effective delay D by cross-correlation (ms)")
    ax[0].set_ylabel("Delay-aligned RMSE (deg/s)")
    ax[0].set_title("Delay–accuracy (dots: all params, line: best per d, dashed: offline)")
    ax[1].set_xlabel("Allowed delay d (ms)")
    ax[1].set_ylabel("RMSE at labeled time x̂[n−d] (deg/s)")
    ax[1].set_title("Fixed-lag: accuracy vs allowed delay")
    for a in ax:
        a.grid(alpha=.3)
        a.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_tradeoff.png"), dpi=150)
    plt.close(fig)
    # 2) 이벤트
    evs = [k for k in ("HS", "TO", "MSW") if f"{k}_bias_ms" in env]
    if evs:
        fig, ax = plt.subplots(2, len(evs), figsize=(4.5 * len(evs), 7), squeeze=False)
        for j, k in enumerate(evs):
            for fam, g in env.groupby("family"):
                rt = g[~np.isinf(g["d"])].sort_values("d")
                ax[0, j].plot(rt["d_ms"], rt[f"{k}_det_ms"], "o-", color=col[fam], label=FAMILY_KO[fam])
                ax[1, j].plot(rt["d_ms"], rt[f"{k}_jitter_ms"], "o-", color=col[fam], label=FAMILY_KO[fam])
                ax[1, j].axhline(g[np.isinf(g["d"])][f"{k}_jitter_ms"].values[0], color=col[fam], ls="--", lw=1)
            ax[0, j].set_title(f"{k}: real-time detection latency")
            ax[0, j].set_ylabel("ms")
            ax[1, j].set_title(f"{k}: jitter (SD of timing error)")
            ax[1, j].set_xlabel("Allowed delay d (ms)")
            ax[1, j].set_ylabel("ms")
            for a in ax[:, j]:
                a.grid(alpha=.3)
        ax[0, 0].legend()
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_events.png"), dpi=150)
        plt.close(fig)
    # 3) 파형 예시
    name, x, ref, ev, fs_s, kind = sigs[0]
    i0 = int(len(x) / 2)
    w = slice(i0, i0 + int(2.5 * fs_s))
    t = np.arange(len(x))[w] / fs_s * 1000
    fig, ax = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
    for k, fam in enumerate(("butter", "oneeuro", "kalman")):
        a = ax[k]
        a.plot(t, x[w], color="#bbb", lw=.8, label="raw")
        a.plot(t, ref[w], "k", lw=2, label="reference")
        for d, ls in ((0, "-"), (3, "--"), (None, ":")):
            p = json.loads(env[(env["family"] == fam) & ((env["d"] == d) if d is not None else np.isinf(env["d"]))]
                           ["params_mode"].values[0])
            y = sig1d.run(fam, x, fs_s, d, p)
            lab = "offline" if d is None else ("causal" if d == 0 else f"fixed-lag d={1000 * d / fs_s:.0f} ms")
            a.plot(t, y[w], ls, color=col[fam], lw=1.4, label=lab)
        a.set_ylabel(f"{FAMILY_KO[fam]}\ndeg/s")
        a.legend(ncol=5, fontsize=8)
        a.grid(alpha=.3)
    ax[-1].set_xlabel(f"time (ms)  [{name}, outputs in real-time order]")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_waveforms.png"), dpi=150)
    plt.close(fig)
    # 4) Winter
    fig, a = plt.subplots(figsize=(6, 4))
    for nm, inf in info.items():
        a.plot(inf["fcs"], inf["R"], lw=1, label=nm)
    a.set_xlabel("cut-off (Hz)")
    a.set_ylabel("residual RMS (deg/s)")
    a.set_title("Winter residual analysis")
    a.grid(alpha=.3)
    a.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_winter.png"), dpi=150)
    plt.close(fig)


def aaf_experiment(F, fs):
    """같은 신호를 AAF 있음 / 없음으로 표본화 → 사후 최선 필터로 지운 뒤에도 남는 오차 (지연 맞춘 RMSE).
    진동은 fs+4 Hz → 표본화 뒤 4 Hz (보행 대역) 로 접힌다."""
    res = {}
    for aaf in (True, False):
        ref, y, _ = latency.synth_gyro(F, fs_out=fs, aaf=aaf, vib_amp=20.0, seed=3)
        best = np.inf
        for fc in (4, 6, 8, 10, 12):
            z = sig1d.butter_zero_phase(y, fs, fc)
            D = latency.xcorr_delay(z, ref, fs)
            e = (latency.shift(z, D) - ref)[240:-240]
            best = min(best, float(np.sqrt(np.nanmean(e ** 2))))
        res["AAF 있음" if aaf else "AAF 없음"] = best
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="*", help="DOT 녹화 폴더 (여러 개 가능)")
    ap.add_argument("--synth", action="store_true")
    ap.add_argument("--fs", type=float, default=120.0, help="--synth 표본화 주파수 (DOT 120, 발표 계획 100)")
    ap.add_argument("--n-synth", type=int, default=3, help="합성 신호 개수 (다른 난수)")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--sides", nargs="+", default=["R", "L"])
    ap.add_argument("--events", help="이벤트 참값: 'foot' (같은 다리 발 센서, 독립 기준) 또는 영상 판독 CSV (trial,side,event,time_s)")
    ap.add_argument("--tol", type=float, default=0.10, help="d*: 사후 기준선 RMSE 의 (1+tol) 안")
    ap.add_argument("--tol-abs", type=float, default=0.5, help="d*: 여기에 더하는 절대 여유 (deg/s)")
    ap.add_argument("--inject", choices=list(NOISE_LEVELS), help="반합성: 실제 보행 파형 + 잡음 · 착지 충격")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out")
    a = ap.parse_args()
    if not a.synth and not a.folder:
        ap.error("폴더 또는 --synth")
    if a.synth:
        F = np.load(TEMPLATE) if os.path.exists(TEMPLATE) else None
        if F is None:
            raise SystemExit(f"{TEMPLATE} 없음 → 실제 걷기 녹화로 먼저: python latency_study.py <폴더> --save-template")
        sigs = []
        for s in range(a.n_synth):
            ref, y, ev = latency.synth_gyro(F, fs_out=a.fs, seed=s)
            sigs.append((f"SYNTH{s}", y, ref, ev, a.fs, "synthetic truth"))
        out = a.out or os.path.join("results", f"latency_synth_{int(a.fs)}Hz")
    else:
        sigs = human_signals(a)
        if not sigs:
            raise SystemExit("걷기 정강이 신호 없음")
        tag = "_".join(sigs[0][0].split("_")[:2])
        if a.inject:
            sigs = inject_all(sigs, a.inject, a.seed)
            tag += f"_inject_{a.inject}"
        out = a.out or os.path.join("results", f"latency_{tag}")
        if not os.path.exists(TEMPLATE):       # 합성용 보행 모양 저장 (첫 신호)
            os.makedirs(os.path.dirname(TEMPLATE), exist_ok=True)
            np.save(TEMPLATE, latency.make_template(sigs[0][2], sigs[0][4]))
            print(f"합성용 정강이 자이로 모양 저장: {TEMPLATE}")
    os.makedirs(out, exist_ok=True)
    print(f"결과 폴더: {out}")
    rows, info = [], {}
    for s in sigs:
        r, inf = study_signal(*s, a)
        rows += r
        info[s[0]] = inf
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out, "curves.csv"), index=False, float_format="%.4f")
    env = envelope(df)
    env.to_csv(os.path.join(out, "envelope.csv"), index=False, float_format="%.4f")
    fs = sigs[0][4]
    ds, base, thr = d_star(df, env, a.tol, a.tol_abs)
    x0 = sigs[0][1]
    c = costs(x0, fs)
    h1 = float(np.max(np.abs(sig1d.butter_causal_stream(x0, fs, 8) - sig1d.butter_causal(x0, fs, 8))))
    plots(df, env, info, sigs, out, fs)

    L = [f"# 지연–정확도 결과 ({out})", "",
         f"신호 {len(sigs)} 개, {fs:.0f} Hz, 기준: {sigs[0][5]}", ""]
    L += ["## 계열별 d 에 따른 최선 (파라미터 격자 중 RMSE_aligned 최소, 신호 평균)", "",
          "| 계열 | d (ms) | D 실효 지연 (ms) | RMSE 정렬 (deg/s) | RMSE x̂[n−d] | HS 검출지연 (ms) | HS 지터 (ms) | TO 지터 (ms) |",
          "|---|---|---|---|---|---|---|---|"]
    for _, r in env.sort_values(["family", "d"]).iterrows():
        dms = "사후" if np.isinf(r["d"]) else f"{r['d_ms']:.0f}"
        L.append(f"| {FAMILY_KO[r['family']]} | {dms} | {r['D_ms']:.1f} | {r['rmse_aligned']:.2f} | "
                 f"{r['rmse_nominal']:.2f} | {r.get('HS_det_ms', np.nan):.1f} | {r.get('HS_jitter_ms', np.nan):.1f} | "
                 f"{r.get('TO_jitter_ms', np.nan):.1f} |")
    L += ["", f"## d* (사후 기준선 = 계열 중 최선 사후 RMSE {base:.2f} deg/s, 도달 = {thr:.2f} 이하)", ""]
    for fam, (dm, r) in ds.items():
        L.append(f"- {FAMILY_KO[fam]}: d* (실효 지연 D) = " + ("도달 못 함 (≤ 200 ms)" if r is None else
                 f"{dm:.1f} ms  (허용 지연 d = {1000 * r['d'] / fs:.0f} ms, 파라미터 {r['params']}, RMSE {r['rmse_aligned']:.2f})"))
    if sigs[0][5].startswith("zero-phase"):
        L += ["", "※ 영상 참값 없이 영위상 버터워스를 기준으로 썼다 → 버터워스 사후는 기준 자신이라 0. "
              "인체 결과는 --events (영상 HS · TO) 로 다시 돌릴 것."]
    L += ["", f"## H1: 표본 하나씩 계산 (MCU 식) vs 일괄 계산 최대 차이 = {h1:.2e} deg/s", "",
          "## 계산 비용 (파이썬 인과형, µs/표본; MCU 측정은 따로)", ""]
    L += [f"- {k}: {v:.1f}" for k, v in c.items()]
    if a.synth:
        aa = aaf_experiment(np.load(TEMPLATE), fs)
        L += ["", f"## 앨리어싱 ({fs + 4:.0f} Hz 진동 20 deg/s → 4 Hz 로 접힘, 사후 최선 버터워스 뒤 남는 RMSE)", ""]
        L += [f"- {k}: {v:.2f} deg/s" for k, v in aa.items()]
    txt = "\n".join(L)
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as f:
        f.write(txt)
    print("\n" + txt)


if __name__ == "__main__":
    main()
