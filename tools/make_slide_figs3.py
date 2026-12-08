"""5 · 6장 그림 다시 그리기 (범례를 흰 상자로 분리, 글씨와 선이 겹치지 않게) → results/slides_final/

  G10_result_A_single.png  (5장 왼쪽: 방법 ① 지연–모양 차이 곡선)
  G9a_method1.png          (5장 오른쪽: 방법 ① 설명, 한 걸음 확대)
  G9b_method2.png          (6장 오른쪽: 방법 ② 설명, 잡음 넣은 한 걸음)

슬라이드 칸 비율에 맞춰 고정 크기로 저장한다 (bbox_inches='tight'를 쓰지 않음):
  G10 = 1058 × 707,  G9a · G9b = 607 × 415 (슬라이드 픽셀, 144/inch)
"""
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import filters as F
import logio
import analyze as AN  # noqa: F401  (한글 글꼴 설정)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "slides_final")
plt.rcParams.update({"font.size": 15, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False})
C_BW, C_1E, C_KF, C_OFF, C_RAW = "#1f5fad", "#d9572b", "#2e8b57", "#111111", "#b0b5bb"
EDGE, INK = "#cdd3da", "#3d4756"
DPI = 200
LEG = dict(frameon=True, facecolor="white", edgecolor=EDGE, framealpha=1.0, fancybox=True, borderpad=0.8)
BOX = dict(boxstyle="round,pad=0.35", fc="white", ec="none", alpha=0.92)


def legend(obj, **kw):
    lg = obj.legend(**{**LEG, **kw})
    lg.get_frame().set_linewidth(1.4)
    return lg


# ----------------------------------------------------------------- 자료: 방법 ① 곡선 (12 신호)
dfA = pd.read_csv(os.path.join(ROOT, "results/A_real/metrics.csv"))
gA = dfA[(dfA.fc == 10) & dfA.speed.isin(("SLOW", "FAST"))]
cvA = {}
for fam, ko, col in (("Butterworth", "Butterworth", C_BW), ("1euro", "1€", C_1E), ("Kalman", "칼만", C_KF)):
    rt = gA[(gA.family == fam) & (gA.timing == "causal")][["lat", "rmse_common"]].median().values
    fl = gA[(gA.family == fam) & (gA.timing == "fixed-lag")].groupby("d")[["lat", "rmse_common"]].median().sort_index().values
    cvA[ko] = (rt, fl, col)
thrA = 0.3 * gA[gA.name == "raw"].rmse_common.median()
kf2 = gA[gA.name == "KF fixed-lag d=2"][["lat", "rmse_common"]].median().values
bwr = cvA["Butterworth"][0]

# ----------------------------------------------------------------- G10
fig = plt.figure(figsize=(1058 / 144 * 1.3, 707 / 144 * 1.3), dpi=DPI)
ax = fig.add_axes([0.095, 0.27, 0.885, 0.70])
ax.axhspan(0, thrA, color=C_KF, alpha=.09); ax.axhline(thrA, color=C_KF, lw=1.2, ls="--")
ax.text(103, thrA * 0.5, "녹화 후만큼\n정확한 영역", color=C_KF, fontsize=14, ha="right", va="center", weight="bold")
for name, (rt, fl, col) in cvA.items():
    ax.plot(fl[:, 0], fl[:, 1], "s-", color=col, lw=2.6, ms=8, label=f"{name}: 고정지연")
for name, (rt, fl, col) in cvA.items():
    ax.plot(*rt, "o", color=col, ms=14, mfc="white", mew=3, label=f"{name}: 실시간", zorder=5)
ax.annotate("고정지연 칼만:\n19 ms에 녹화 후만큼 정확", xy=tuple(kf2), xytext=(0, 0.42), fontsize=14, color=C_KF, weight="bold",
            va="center", ha="left", bbox=BOX, arrowprops=dict(arrowstyle="->", color=C_KF, lw=2.2, shrinkB=6))
ax.annotate("실시간 Butterworth:\n24 ms 늦고도 못 미침", xy=tuple(bwr), xytext=(44, 3.75), fontsize=14, color=C_BW, weight="bold",
            va="center", bbox=BOX, arrowprops=dict(arrowstyle="->", color=C_BW, lw=2, shrinkB=8))
ax.set(xlabel="늦어지는 시간 (ms)", ylabel="녹화 후 결과와의 모양 차이 (도/초)", xlim=(-3, 105), ylim=(0, 5.6))
ax.grid(alpha=.25)
h, l = ax.get_legend_handles_labels()
order = [0, 3, 1, 4, 2, 5]                       # 열마다 같은 필터 (고정지연 / 실시간)
legend(fig, handles=[h[i] for i in order], labels=[l[i] for i in order], loc="lower center", bbox_to_anchor=(0.53, 0.015),
       ncol=3, fontsize=12.5, columnspacing=2.2, handlelength=2.2)
fig.savefig(os.path.join(OUT, "G10_result_A_single.png"), dpi=DPI)
plt.close(fig)

# ----------------------------------------------------------------- 자료: 한 걸음 (S03 보통 속도 오른쪽)
d, meta, fs = logio.load(os.path.join(ROOT, "results/live/2026-12-02/prepared/S03_WALK_NORM_R.csv"))
x, t = d["w"], d["t"]
q = F.kalman_q_for_cutoff(10, fs, 1.0, "rts")
bw_rt = F.butter_causal(x, 10, fs)
kf_fl = F.kalman_family(x, fs, q, 1.0, (2,))[2]
off = F.butter_offline(x, 10, fs)
hs_true = logio.events(d, 1); c = hs_true[len(hs_true) // 2]


def hs_of(y):
    e = F.detect_events(y, fs)["hs"] / fs
    return e[np.argmin(np.abs(e - c))]


SMALL = (607 / 144 * 1.15, 415 / 144 * 1.15)
RECT = [0.215, 0.205, 0.765, 0.585]
TOPLEG = dict(loc="upper center", bbox_to_anchor=(0.56, 0.99), ncol=2, fontsize=10.5, handlelength=2.0, columnspacing=1.4, borderpad=0.6)

# ----------------------------------------------------------------- G9a
fig = plt.figure(figsize=SMALL, dpi=DPI)
a = fig.add_axes(RECT)
m = (t > c - 0.12) & (t < c + 0.16)
a.plot(t[m] - c, off[m], color=C_OFF, lw=3.2, label="기준 = 녹화 후 결과")
a.plot(t[m] - c, bw_rt[m], color=C_BW, lw=2.4, label="실시간 Butterworth")
a.plot(t[m] - c, kf_fl[m], "--", color=C_KF, lw=2.6, label="고정지연 칼만 (17 ms 대기)")
e0 = hs_of(off)
a.axvline(e0 - c, color="#999", lw=1, ls=":")
for y_, col, yv in ((bw_rt, C_BW, -158), (kf_fl, C_KF, -212)):
    e = hs_of(y_)
    a.plot(e - c, np.interp(e, t, y_), "o", ms=10, color=col, mec="white", mew=2, zorder=5)
    a.annotate("", xy=(e - c, yv), xytext=(e0 - c, yv), arrowprops=dict(arrowstyle="->", color=col, lw=2.2))
    a.text(e - c + 0.008, yv, f"{1000 * (e - e0):.0f} ms 늦음", color=col, fontsize=13, weight="bold", va="center", bbox=BOX)
a.plot(e0 - c, np.interp(e0, t, off), "o", ms=10, color=C_OFF, mec="white", mew=2, zorder=5)
a.set(xlim=(-0.125, 0.165), ylim=(-240, 265), xlabel="시간 (초, 0 = 뒤꿈치 닿는 순간)", ylabel="회전 속도 (도/초)")
a.set_yticks([-100, 0, 100, 200])
a.grid(alpha=.25)
legend(fig, **TOPLEG)
fig.savefig(os.path.join(OUT, "G9a_method1.png"), dpi=DPI)
plt.close(fig)

# ----------------------------------------------------------------- G9b
mm2 = (t > c - 0.12) & (t < c + 0.16); tt2 = t[mm2] - c
rng2 = np.random.default_rng(3)
noisy2 = off[mm2] + 5 * rng2.standard_normal(mm2.sum()) + \
    80 * np.exp(-np.clip(tt2, 0, None) / 0.03) * np.sin(2 * np.pi * 30 * np.clip(tt2, 0, None)) * (tt2 > 0)
xs2 = off.copy(); xs2[mm2] = noisy2
kfn2 = F.kalman_family(xs2, fs, q, 1.0, (2,))[2]
kfn2s = np.concatenate([kfn2[2:], [np.nan, np.nan]])[mm2]
fig = plt.figure(figsize=SMALL, dpi=DPI)
b = fig.add_axes(RECT)
b.plot(tt2, noisy2, color=C_RAW, lw=1.8, label="잡음 · 충격 넣은 신호")
b.plot(tt2, off[mm2], color=C_OFF, lw=3.2, label="기준 = 잡음 전 정답")
b.plot(tt2, kfn2s, "--", color=C_KF, lw=2.6, label="고정지연 칼만 결과")
b.set(xlim=(-0.125, 0.165), ylim=(-135, 260), xlabel="시간 (초, 0 = 뒤꿈치 닿는 순간)", ylabel="회전 속도 (도/초)")
b.set_yticks([-100, 0, 100, 200])
b.grid(alpha=.25)
legend(fig, **TOPLEG)
fig.savefig(os.path.join(OUT, "G9b_method2.png"), dpi=DPI)
plt.close(fig)
print("G10 G9a G9b done")
