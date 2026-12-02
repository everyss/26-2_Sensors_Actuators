"""영상 (track_foot.py 결과) → 카메라 쪽 발 HS · TO → IMU 와 시각 맞추기 → 발 IMU · 정강이 이벤트 검증.

    python video/video_events.py results/video_S03/track.npz data/live/1202/dot --cond 1202_S03_WALK_NORM --side R

시각 맞추기 (이벤트 정의와 독립): 영상의 발 기울기 변화율 (신발 앞 · 뒤 바닥 높이 차이로 잰 각도의 미분) 과
발 IMU 의 시상면 각속도를 상호상관. 먼저 걷기 시작 · 끝 (움직임 크기) 으로 대략, 그다음 ±0.6 s 안에서 정밀.
영상 이벤트 (참값):
  HS = 발 표지 (센서) 가 가장 앞에 온 순간 (Zeni 2008, 트레드밀 표준 방법). 근접 프레임으로 뒤꿈치가
       이 무렵 벨트에 닿아 있음을 확인. ('뒤꿈치 멈춤' 정의는 청바지 밑단이 뒤꿈치를 가려 발바닥 닿음 쪽으로 늦어 참고만)
  TO = 앞코 바닥이 올라가기 시작한 순간 (올라가는 속도가 최대의 20 % 를 넘는 순간)
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from imufilt import io_dot, latency, sig1d  # noqa: E402

FS = 120.0


def medfilt_nan(x, k=5):
    y = x.copy()
    ok = np.isfinite(x)
    if ok.sum() > k:
        y[ok] = signal.medfilt(x[ok], k)
    return y


def ground_fit(z, L):
    """디딤기 프레임: 뒤꿈치 · 앞코 바닥 높이 차 ≤ 1 px 이고 둘 다 그 x 근처에서 가장 낮은 축 → y = a x + b."""
    xm = 0.5 * (z["xmin"] + z["xmax"])
    hy, ty = z["heel_y"], z["toe_y"]
    flat = np.isfinite(hy) & np.isfinite(ty) & (np.abs(hy - ty) <= 1.0)
    xs, ys = [], []
    bins = np.linspace(np.nanpercentile(xm[flat], 2), np.nanpercentile(xm[flat], 98), 15)
    for a, b in zip(bins[:-1], bins[1:]):
        m = flat & (xm >= a) & (xm < b)
        if m.sum() > 50:
            xs.append(np.median(xm[m]))
            ys.append(np.percentile(np.maximum(hy[m], ty[m]), 90))
    p = np.polyfit(xs, ys, 1)
    return p


def lower_envelope(x, y, step=20, q=97):
    """x 칸마다 y 의 높은 백분위 (영상 y 는 아래로 +, 그러니 '가장 낮은 위치') → 2 차 다항식.
    카메라가 걷는 방향에 정확히 수직이 아니면 발이 벨트를 따라 뒤로 갈 때 멀어져 영상에서 위로 올라간다
    → 벨트 높이가 x 에 따라 달라서 x 별로 따로 잰다."""
    ok = np.isfinite(x) & np.isfinite(y)
    xs, ys, ws = [], [], []
    for a in np.arange(np.nanmin(x[ok]), np.nanmax(x[ok]), step):
        m = ok & (x >= a) & (x < a + step)
        if m.sum() > 150:
            xs.append(np.median(x[m]))
            ys.append(np.percentile(y[m], q))
            ws.append(np.sqrt(m.sum()))
    return np.polyfit(xs, ys, 2, w=ws)


def video_signals(z, half_len):
    t = z["t"]
    hy, ty = medfilt_nan(z["heel_y"]), medfilt_nan(z["toe_y"])
    L = z["xmax"] - z["xmin"]
    xh = z["xmin"] + 0.125 * L
    xt = z["xmax"] - 0.125 * L
    ph, pt = lower_envelope(xh, hy), lower_envelope(xt, ty)
    p = (ph, pt)
    h_heel = np.polyval(ph, xh) - hy           # 위로 + (px)
    h_toe = np.polyval(pt, xt) - ty
    pitch = np.degrees(np.arctan2(hy - ty, np.maximum(0.75 * L, 1)))   # + = 앞코 들림 (발등 굽힘)
    return t, h_heel, h_toe, pitch, p


def velocity_events(z, frac=0.2, fs=240.0):
    """절대 바닥 높이 없이 이벤트 (카메라 각도 · 원근에 강함).
    HS  = 발 표지가 가장 앞에 온 순간 (-0.1 s) 부터 0.35 s 안에서 뒤꿈치가 내려오는 속도의 최대 뒤,
          그 속도가 최대의 frac 아래로 떨어진 첫 순간 (= 뒤꿈치가 벨트에 닿아 멈춤)
    TO  = 발 표지가 가장 뒤에 온 순간 근처에서 앞코가 올라가는 속도의 최대 앞,
          그 속도가 최대의 frac 아래였던 마지막 순간 (= 앞코가 벨트를 떠나기 시작)
    Zeni (2008) 표지 방법도 같이: HS = 가장 앞, TO = 가장 뒤 (트레드밀 동작분석에서 흔히 쓰는 방법)."""
    t = z["t"]
    tg = np.arange(t[0], t[-1], 1 / fs)
    cx = lowpass(resample(t, medfilt_nan(z["cx"], 5), tg), fs, 8.0)
    hy = lowpass(resample(t, medfilt_nan(z["heel_y"], 9), tg), fs, 15.0)
    ty = lowpass(resample(t, medfilt_nan(z["toe_y"], 9), tg), fs, 15.0)
    vh = np.gradient(hy, 1 / fs)          # + = 뒤꿈치가 영상에서 내려감 (바닥 쪽)
    vt = -np.gradient(ty, 1 / fs)         # + = 앞코가 올라감
    ok = np.isfinite(cx)
    pk, _ = signal.find_peaks(np.where(ok, cx, -1e9), distance=int(0.8 * fs), prominence=40)
    mn, _ = signal.find_peaks(np.where(ok, -cx, -1e9), distance=int(0.8 * fs), prominence=40)
    out = {"HS": [], "TO": [], "HS_zeni": [], "TO_zeni": []}

    def interp_cross(v, i, lvl):          # v[i] 와 v[i+1] 사이에서 lvl 지나는 시각
        a_, b_ = v[i], v[i + 1]
        return tg[i] + (a_ - lvl) / (a_ - b_) / fs if a_ != b_ else tg[i]

    for p in pk:
        if not (0 < p < len(cx) - 1):
            continue
        out["HS_zeni"].append(tg[p])
        a0, a1 = max(0, p - int(0.1 * fs)), min(len(vh) - 2, p + int(0.35 * fs))
        seg = vh[a0:a1]
        if not np.isfinite(seg).any():
            continue
        ip = a0 + int(np.nanargmax(seg))
        lvl = frac * vh[ip]
        j = np.flatnonzero(vh[ip:a1] < lvl)
        if len(j) and vh[ip] > 50:
            i = ip + j[0] - 1
            out["HS"].append(interp_cross(vh, i, lvl))
    for p in mn:
        if not (0 < p < len(cx) - 1):
            continue
        out["TO_zeni"].append(tg[p])
        a0, a1 = max(1, p - int(0.25 * fs)), min(len(vt) - 1, p + int(0.25 * fs))
        seg = vt[a0:a1]
        if not np.isfinite(seg).any():
            continue
        iq = a0 + int(np.nanargmax(seg))
        lvl = frac * vt[iq]
        j = np.flatnonzero(vt[a0:iq + 1] < lvl)
        if len(j) and vt[iq] > 50:
            i = a0 + j[-1]
            out["TO"].append(interp_cross(vt, i, lvl))
    return {k: np.array(v) for k, v in out.items()}


def resample(t_src, x, t_dst):
    ok = np.isfinite(x)
    return np.interp(t_dst, t_src[ok], x[ok], left=np.nan, right=np.nan)


def lowpass(x, fs, fc):
    ok = np.isfinite(x)
    y = np.full_like(x, np.nan)
    if ok.sum() > 30:
        xi = np.interp(np.arange(len(x)), np.flatnonzero(ok), x[ok])
        y = signal.sosfiltfilt(signal.butter(2, fc, fs=fs, output="sos"), xi)
        y[~ok] = np.nan
    return y


def ncc(a, b, lags):
    out = []
    for L in lags:
        if L >= 0:
            x, y = a[L:], b[:len(b) - L]
        else:
            x, y = a[:len(a) + L], b[-L:]
        m = np.isfinite(x) & np.isfinite(y)
        if m.sum() < 200:
            out.append(np.nan)
            continue
        xa, ya = x[m] - x[m].mean(), y[m] - y[m].mean()
        out.append(np.dot(xa, ya) / np.sqrt(np.dot(xa, xa) * np.dot(ya, ya)))
    return np.array(out)


def crossings(h, t, thr, down=True, pre_s=0.1, pre_thr=8.0, fs=240.0):
    """h 가 thr 를 지나는 순간 (선형 보간). down: 위→아래 (HS), 아니면 아래→위 (TO).
    직전 pre_s 동안 (down) 또는 직후 pre_s 동안 (up) h 가 pre_thr 을 넘어야 (진짜 유각기)."""
    out = []
    n = int(pre_s * fs)
    ok = np.isfinite(h)
    for i in range(1, len(h)):
        if not (ok[i] and ok[i - 1]):
            continue
        if down and h[i - 1] > thr >= h[i]:
            w = h[max(0, i - 3 * n):i]
            if np.nanmax(w) > pre_thr:
                out.append(t[i - 1] + (h[i - 1] - thr) / (h[i - 1] - h[i]) * (t[i] - t[i - 1]))
        if not down and h[i - 1] <= thr < h[i]:
            w = h[i:i + 3 * n]
            if len(w) and np.nanmax(w) > pre_thr:
                out.append(t[i - 1] + (thr - h[i - 1]) / (h[i] - h[i - 1]) * (t[i] - t[i - 1]))
    out = np.array(out)
    if len(out) > 1:                     # 0.4 s 안 중복은 첫 것만
        keep = np.r_[True, np.diff(out) > 0.4]
        out = out[keep]
    return out


def pair(est, truth, tol=0.15):
    if len(est) == 0 or len(truth) == 0:
        return np.array([])
    j = np.clip(np.searchsorted(truth, est), 1, len(truth) - 1)
    j = np.where(np.abs(truth[j - 1] - est) < np.abs(truth[j] - est), j - 1, j)
    d = est - truth[j]
    return d[np.abs(d) < tol]


def stats(d):
    d = 1000 * np.asarray(d)
    if len(d) == 0:
        return {"n": 0}
    return {"n": int(len(d)), "bias_ms": float(np.mean(d)), "sd_ms": float(np.std(d, ddof=1)),
            "mae_ms": float(np.mean(np.abs(d)))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("track")
    ap.add_argument("folder")
    ap.add_argument("--cond", required=True)
    ap.add_argument("--side", default="R")
    ap.add_argument("--thr", type=float, default=2.0, help="바닥 판정 높이 (px, 절반 크기 화소 ≈ 2 mm)")
    ap.add_argument("--vel-frac", type=float, default=0.2, help="속도 기준 이벤트: 최대 속도의 이 비율")
    ap.add_argument("--out")
    a = ap.parse_args()
    out = a.out or os.path.dirname(a.track)
    os.makedirs(out, exist_ok=True)
    z = dict(np.load(a.track))
    meta = json.loads(str(z.pop("meta")))
    tv, h_heel, h_toe, pitch, gp = video_signals(z, 85)
    fs_v = 1 / np.median(np.diff(tv))
    px_mm = None

    # ---- IMU
    paths = io_dot.find_trials(a.folder)[a.cond]
    pr = {"SHK": io_dot.read_csv(paths[f"{a.side}_SHK"]), "FT": io_dot.read_csv(paths[f"{a.side}_FT"])}
    io_dot.align_common(pr)
    shk, ft = pr["SHK"], pr["FT"]
    ti = np.arange(len(shk)) / FS
    x = latency.sagittal(shk.gyr, FS)
    fc, *_ = sig1d.winter_fc(x, FS)
    ref = sig1d.butter_zero_phase(x, FS, fc)
    fev = latency.foot_events(ft.gyr, FS, ref)
    f_sag = sig1d.butter_zero_phase(latency.sagittal(ft.gyr, FS), FS, 15.0)
    pk_s, _ = signal.find_peaks(ref, height=0.5 * np.percentile(ref, 99), distance=int(0.6 * FS))
    if np.mean(f_sag[pk_s]) < 0:
        f_sag = -f_sag

    # ---- 시각 맞추기: 1) 움직임 크기 (1 s 이동평균) 2) 발 기울기 변화율 vs 발 각속도
    tg = np.arange(0, tv[-1], 1 / FS)                   # 영상 시각 격자 (120 Hz)
    pv = lowpass(resample(tv, pitch, tg), FS, 12.0)
    dpv = np.gradient(pv, 1 / FS)
    mv = np.abs(np.gradient(lowpass(resample(tv, z["cx"], tg), FS, 5.0), 1 / FS))
    k = int(FS)
    env_v = np.convolve(np.nan_to_num(mv), np.ones(k) / k, "same")
    env_i = np.convolve(np.abs(f_sag), np.ones(k) / k, "same")
    lags = np.arange(int(-40 * FS), int(40 * FS))          # off = 영상시각 − IMU시각, 표본
    # 영상[n] ↔ IMU[n − off]: a = 영상, b = IMU 를 같은 길이로
    n = max(len(env_v), len(env_i)) + 1
    A = np.full(n, np.nan); A[:len(env_v)] = env_v
    B = np.full(n, np.nan); B[:len(env_i)] = env_i
    c1 = ncc(A, B, lags)
    off0 = lags[np.nanargmax(c1)]
    fine = np.arange(off0 - int(0.6 * FS), off0 + int(0.6 * FS) + 1)
    A2 = np.full(n, np.nan); A2[:len(dpv)] = dpv
    B2 = np.full(n, np.nan); B2[:len(f_sag)] = f_sag
    c2 = ncc(A2, B2, fine)
    sgn = 1.0
    if np.nanmax(-c2) > np.nanmax(c2):
        c2, sgn = -c2, -1.0
    i2 = int(np.nanargmax(c2))
    if 0 < i2 < len(c2) - 1:
        y0, y1, y2 = c2[i2 - 1], c2[i2], c2[i2 + 1]
        frac = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    else:
        frac = 0.0
    off = (fine[i2] + frac) / FS
    print(f"시각 맞추기: 대략 {off0 / FS:+.2f} s (상관 {np.nanmax(c1):.2f}) → 정밀 {off:+.4f} s "
          f"(기울기 변화율 vs 발 각속도 상관 {c2[i2]:.2f}, 부호 {sgn:+.0f})")

    # ---- 영상 이벤트 (속도 기준 + Zeni 표지 기준) → IMU 시각
    ve = velocity_events(z, a.vel_frac)
    walk = (ti[int(2 * FS)] + off, ti[-int(2 * FS)] + off)
    inwalk = lambda e: np.asarray(e)[(np.asarray(e) > walk[0]) & (np.asarray(e) < walk[1])] - off
    # 참값: HS = 발 표지가 가장 앞 (Zeni), TO = 앞코가 올라가기 시작 (속도 기준).
    # '뒤꿈치 멈춤' HS 는 청바지 밑단이 뒤꿈치를 가려 실제로는 발바닥이 닿는 쪽 (≈ 100 ms 늦음) 이라 참고만.
    hs_v, to_v = inwalk(ve["HS_zeni"]), inwalk(ve["TO"])
    hs_heelstop, to_z = inwalk(ve["HS"]), inwalk(ve["TO_zeni"])
    print(f"영상 이벤트: HS {len(hs_v)}, TO {len(to_v)} (뒤꿈치 멈춤 HS {len(hs_heelstop)}; "
          f"걸음 주기 {np.median(np.diff(hs_v)):.3f} s)")

    rows = []

    def add(name, hs, to, note="", truth=None):
        th, tt = truth or (hs_v, to_v)
        for ev, est, tru in (("HS", hs, th), ("TO", to, tt)):
            s = stats(pair(np.asarray(est), tru))
            rows.append({"method": name, "event": ev, **s, "note": note})

    add("영상 안 다른 정의 (HS 뒤꿈치 멈춤 · TO 가장 뒤)", hs_heelstop, to_z, "참고: 영상 정의끼리 차이")
    add("발 IMU (HS 0 지남 · TO 밀기 최대)", fev["HS"] / FS, fev["TO"] / FS, "IMU 참값 대용으로 쓴 것")
    ev_ref = latency.detect_events(ref, FS)
    add(f"정강이 자이로, 사후 영위상 버터워스 {fc:.0f} Hz", ev_ref["HS"] / FS, ev_ref["TO"] / FS, "검출 방법 자체의 차이")
    # 실시간 필터 출력 (보정 없이 출력 시각 그대로 = 실제로 알게 되는 시각에 가까움)
    best = {"kalman": {"q": 1e8, "r": 1.0}, "butter": {"fc": 15.0}, "oneeuro": {"min_cutoff": 8.0, "beta": 0.005,
                                                                                 "d_cutoff": 1.0}}
    thr = 0.5 * np.percentile(ref, 99)
    for fam, p in best.items():
        for d in (0, 3):
            y = sig1d.run(fam, x, FS, d, p)
            ev = latency.detect_events(y, FS, thr)
            lab = {"kalman": "Kalman", "butter": "Butterworth", "oneeuro": "1€"}[fam]
            add(f"정강이 {lab} {'인과' if d == 0 else f'고정지연 d={1000 * d / FS:.0f} ms'} (출력 시각)",
                ev["HS"] / FS, ev["TO"] / FS, "검출 방법 차이 + 필터 지연")
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(out, "event_validation.csv"), index=False, float_format="%.2f")

    # ---- 확인: 쿵 (IMU 발 가속도 최대) 이 영상 어디에
    accn = np.linalg.norm(ft.acc, axis=1)
    i_st = int(np.argmax(accn))
    t_st = i_st / FS + off
    j = np.argmin(np.abs(tv - t_st))
    stomp_note = f"IMU 발 가속도 최대 {accn[i_st]:.0f} m/s² @ IMU {i_st / FS:.2f} s → 영상 {t_st:.2f} s (프레임 {j})"
    print(stomp_note)

    # ---- 그림
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(12, 8.5), sharex=True)
    t0 = 60.0
    w = (tv - off > t0) & (tv - off < t0 + 3.5)
    ax[0].plot(tv[w] - off, h_heel[w], label="heel height (video, px)")
    ax[0].plot(tv[w] - off, h_toe[w], label="toe height (video, px)")
    ax[0].axhline(a.thr, color="k", lw=.8, ls=":")
    for e in hs_v[(hs_v > t0) & (hs_v < t0 + 3.5)]:
        ax[0].axvline(e, color="C0", lw=1)
    for e in to_v[(to_v > t0) & (to_v < t0 + 3.5)]:
        ax[0].axvline(e, color="C1", lw=1)
    ax[0].set_ylim(-5, 60)
    ax[0].legend(loc="upper right")
    ax[0].set_title("Video (camera-side foot): vertical lines = video HS (blue) / TO (orange)")
    wi = (ti > t0) & (ti < t0 + 3.5)
    ax[1].plot(ti[wi], f_sag[wi], "k", label="foot gyro sagittal (IMU)")
    ax[1].plot(tg[(tg - off > t0) & (tg - off < t0 + 3.5)] - off, sgn * dpv[(tg - off > t0) & (tg - off < t0 + 3.5)],
               "m", alpha=.7, label="foot pitch rate (video)")
    for e in fev["HS"][(fev["HS"] / FS > t0) & (fev["HS"] / FS < t0 + 3.5)] / FS:
        ax[1].axvline(e, color="C0", ls="--", lw=1)
    for e in fev["TO"][(fev["TO"] / FS > t0) & (fev["TO"] / FS < t0 + 3.5)] / FS:
        ax[1].axvline(e, color="C1", ls="--", lw=1)
    ax[1].legend(loc="upper right")
    ax[1].set_ylabel("deg/s")
    ax[1].set_title("Sync check + foot-IMU events (dashed)")
    ax[2].plot(ti[wi], ref[wi], "k", label="shank gyro sagittal (offline)")
    for e in hs_v[(hs_v > t0) & (hs_v < t0 + 3.5)]:
        ax[2].axvline(e, color="C0", lw=1)
    for e in to_v[(to_v > t0) & (to_v < t0 + 3.5)]:
        ax[2].axvline(e, color="C1", lw=1)
    ax[2].legend(loc="upper right")
    ax[2].set_ylabel("deg/s")
    ax[2].set_xlabel("IMU time (s)")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_video_sync.png"), dpi=140)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    for axx, ev in zip(axs, ("HS", "TO")):
        for lab, est, col in (("foot IMU", fev[ev] / FS, "C2"), ("shank (offline)", ev_ref[ev] / FS, "C3")):
            d = 1000 * pair(np.asarray(est), hs_v if ev == "HS" else to_v)
            axx.hist(d, bins=np.arange(-120, 160, 5), alpha=.6, color=col, label=f"{lab}: {np.mean(d):+.0f} ± {np.std(d):.0f} ms")
        axx.axvline(0, color="k", lw=.8)
        axx.set_title(f"{ev}: IMU event − video event")
        axx.set_xlabel("ms")
        axx.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_video_hist.png"), dpi=140)
    plt.close(fig)

    L = [f"# 영상 검증 ({a.cond}, 카메라 쪽 = {a.side})", "",
         f"- 영상: {len(tv)} 프레임, 평균 {fs_v:.1f} fps (가변, 프레임마다 실제 시각 사용)",
         f"- 시각 맞추기: 영상 = IMU + {off:.4f} s (기울기 변화율 상관 {c2[i2]:.2f}; 대략 맞추기 상관 {np.nanmax(c1):.2f})",
         f"- {stomp_note}",
         f"- 바닥 판정 높이 {a.thr:g} px (절반 크기 화소), 벨트 높이 = x 별 가장 낮은 위치 (2 차식, 뒤꿈치 · 앞코 따로)",
         f"- 영상 이벤트: HS {len(hs_v)} 개, TO {len(to_v)} 개", "",
         "| 방법 | 이벤트 | n | 평균 차이 (ms, + = IMU 가 늦음) | SD (ms) | 평균 절대 (ms) | 비고 |", "|---|---|---|---|---|---|---|"]
    for _, r in R.iterrows():
        L.append(f"| {r['method']} | {r['event']} | {r['n']} | {r.get('bias_ms', np.nan):+.1f} | {r.get('sd_ms', np.nan):.1f} | "
                 f"{r.get('mae_ms', np.nan):.1f} | {r['note']} |")
    txt = "\n".join(L)
    open(os.path.join(out, "video_validation.md"), "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
