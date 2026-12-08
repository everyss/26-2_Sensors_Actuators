"""누구나 이해할 수 있는 발표 그림 (전문용어 없이, 그림 안에 설명을 직접 씀) → results/slides_final/"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
import filters as F, logio
import analyze as AN  # 한글 글꼴

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "slides_final"); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 15, "axes.unicode_minus": False, "axes.spines.top": False, "axes.spines.right": False})
C_BW, C_1E, C_KF, C_OFF, C_RAW, C_RED = "#1f5fad", "#d9572b", "#2e8b57", "#111111", "#b0b5bb", "#c00000"
NOTEXT = os.environ.get("NOTEXT")        # "all" = 글씨 전부 제거, "axis" = 축 숫자만 남김


def _strip_text(fig, keep_ticks):
    from matplotlib.text import Annotation
    for ax in fig.axes:
        ax.set_title(""); ax.set_xlabel(""); ax.set_ylabel("")
        if not keep_ticks:
            ax.tick_params(labelbottom=False, labelleft=False)
        if ax.get_legend():
            ax.get_legend().remove()
        for t in list(ax.texts):
            if isinstance(t, Annotation):
                t.set_text("")          # 화살표는 남김
            else:
                t.remove()
    for lg in list(fig.legends):
        lg.remove()
    for t in list(fig.texts):
        t.remove()
    fig.suptitle("")


def save(fig, name):
    if NOTEXT:
        _strip_text(fig, keep_ticks=(NOTEXT == "axis"))
        d = os.path.join(OUT, "notext" if NOTEXT == "all" else "notext_axisnum"); os.makedirs(d, exist_ok=True)
        fig.savefig(os.path.join(d, name), dpi=200, bbox_inches="tight", transparent=False)
    else:
        fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)

# 공통 자료: S03 보통 속도 오른쪽 정강이 한 걸음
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


# ----------------------------------------------------------------- G1 배경: 실시간 필터는 늦다
m = (t > c - 0.55) & (t < c + 0.3)
fig, ax = plt.subplots(figsize=(8.6, 4.6))
ax.plot(t[m] - c, x[m], color=C_RAW, lw=2, label="센서 원래 신호 (잔떨림 있음)")
ax.plot(t[m] - c, bw_rt[m], color=C_BW, lw=2.8, label="실시간 필터 결과")
ax.plot(t[m] - c, off[m], color=C_OFF, lw=2.8, label="녹화 후(사후) 필터 결과")
e_off, e_rt = hs_of(off), hs_of(bw_rt)
for e, col in ((e_off, C_OFF), (e_rt, C_BW)):
    ax.plot(e - c, np.interp(e, t, off if col == C_OFF else bw_rt), "o", ms=12, color=col, mec="white", mew=2, zorder=5)
yb = np.interp(e_off, t, off) - 45
ax.annotate("", xy=(e_rt - c, yb), xytext=(e_off - c, yb), arrowprops=dict(arrowstyle="<->", color=C_RED, lw=2.5))
ax.text((e_off + e_rt) / 2 - c + 0.03, yb - 30, f"{1000 * (e_rt - e_off):.0f} ms 늦게 알아챔", color=C_RED, ha="center", fontsize=16, weight="bold")
ax.annotate("뒤꿈치가 땅에 닿는 순간\n(점 = 필터 결과로 찾은 시각)", xy=(e_off - c, np.interp(e_off, t, off)), xytext=(0.12, 120),
            fontsize=13, color="#444", arrowprops=dict(arrowstyle="->", color="#777", lw=1.5))
ax.set(xlabel="시간 (초)", ylabel="정강이 회전 속도 (도/초)", ylim=(-210, 320))
ax.set_xticks([-0.4, -0.2, 0, 0.2]); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=12, frameon=False)
ax.grid(alpha=.25)
save(fig, "G1_background.png")

# ----------------------------------------------------------------- G2 세 가지 방식 (타임라인)
fig, ax = plt.subplots(figsize=(11, 5.0))
N, now, dwait = 20, 13, 3
rows = [("① 실시간", "지금까지 들어온 값만 보고 바로 결과", list(range(0, now + 1)), now, C_BW, "빠름 · 대신 덜 정확"),
        ("② 고정지연", f"{dwait}칸만 기다렸다가 '조금 뒤' 값도 함께 봄", list(range(0, now + 1)), now - dwait, C_KF, "조금 늦음 · 대신 정확"),
        ("③ 사후", "녹화를 다 끝낸 뒤 앞뒤를 모두 봄", list(range(0, N)), now - dwait, C_OFF, "가장 정확 · 실시간 불가")]
for k, (name, desc, used, out, col, verdict) in enumerate(rows):
    y = 2 - k
    xs = np.arange(N)
    ax.scatter(xs, np.full(N, y), s=150, c=[col if i in used else "#e3e6ea" for i in xs], zorder=3)
    ax.scatter([out], [y], s=480, facecolors="none", edgecolors=C_RED, linewidths=3, zorder=4)
    if k == 1:
        ax.add_patch(Rectangle((now - dwait + 0.5, y - 0.28), dwait, 0.56, fill=False, ec=C_KF, lw=2, ls=":"))
    ax.text(-1.0, y + 0.12, name, ha="right", va="center", fontsize=18, weight="bold", color=col)
    ax.text(-1.0, y - 0.25, desc, ha="right", va="center", fontsize=11.5, color="#444")
    ax.text(N + 0.2, y, verdict, va="center", fontsize=14, color=col, weight="bold")
ax.axvline(now + 0.5, color="#888", ls="--", lw=1.5); ax.text(now + 0.6, 2.45, "← 지금", color="#666", fontsize=13)
ax.text(-12, -0.8, "● 색칠한 점 = 계산에 쓰는 측정값        ○ 빨간 원 = 결과가 나오는 시점 (늦을수록 오른쪽에서 멀어짐)", fontsize=12.5, color="#444")
ax.set_xlim(-12.5, N + 6.5); ax.set_ylim(-1.0, 2.7); ax.axis("off")
save(fig, "G2_three_ways.png")

# ----------------------------------------------------------------- G3 실험 그림 (사람 + 센서)
fig, ax = plt.subplots(figsize=(5.6, 6.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 11); ax.axis("off")
ax.add_patch(Circle((5, 9.7), 0.7, fc="#d7dbe0"))                      # 머리
ax.plot([5, 5], [9, 5.6], color="#9aa1aa", lw=10, solid_capstyle="round")     # 몸통
ax.plot([5, 3.6, 3.2], [8.3, 6.9, 5.6], color="#9aa1aa", lw=7, solid_capstyle="round")
ax.plot([5, 6.4, 6.9], [8.3, 7.0, 5.8], color="#9aa1aa", lw=7, solid_capstyle="round")
ax.plot([5, 4.0, 3.6], [5.6, 3.6, 1.6], color="#9aa1aa", lw=9, solid_capstyle="round")  # 왼다리
ax.plot([5, 6.0, 6.6], [5.6, 3.7, 1.7], color="#9aa1aa", lw=9, solid_capstyle="round")  # 오른다리
ax.plot([3.6, 2.8], [1.6, 1.5], color="#9aa1aa", lw=8, solid_capstyle="round"); ax.plot([6.6, 7.4], [1.7, 1.6], color="#9aa1aa", lw=8, solid_capstyle="round")
ax.add_patch(Rectangle((1.0, 0.7), 8, 0.5, fc="#cfd4da")); ax.text(5, 0.25, "트레드밀 (시속 2 · 4 km)", ha="center", fontsize=13)
for (sx, sy) in [(5, 5.9), (5, 7.8), (4.5, 4.6), (5.5, 4.7)]:
    ax.add_patch(Rectangle((sx - 0.25, sy - 0.2), 0.5, 0.4, fc="#bfc4ca", ec="white"))
for (sx, sy) in [(3.8, 2.6), (6.3, 2.7)]:
    ax.add_patch(Rectangle((sx - 0.3, sy - 0.25), 0.6, 0.5, fc=C_BW, ec="white", lw=1.5))
for (sx, sy) in [(3.2, 1.55), (7.0, 1.65)]:
    ax.add_patch(Rectangle((sx - 0.3, sy - 0.22), 0.6, 0.44, fc=C_RED, ec="white", lw=1.5))
ax.annotate("정강이 센서\n= 필터를 시험할 신호", xy=(6.6, 2.7), xytext=(7.4, 4.3), fontsize=13, color=C_BW, weight="bold",
            arrowprops=dict(arrowstyle="->", color=C_BW, lw=2))
ax.annotate("발 센서\n= 정답 (뒤꿈치 닿는 시각)", xy=(3.0, 1.5), xytext=(0.0, 3.3), fontsize=13, color=C_RED, weight="bold",
            arrowprops=dict(arrowstyle="->", color=C_RED, lw=2))
ax.text(7.3, 7.3, "회색 = 이번 분석에\n쓰지 않은 센서", fontsize=11, color="#888")
save(fig, "G3_experiment.png")

# ----------------------------------------------------------------- G4 (A) 어떻게 비교했나: 늦어진 만큼 당겨서 모양 비교
def shifted(y):
    D = F.delay_and_rmse(y, off, fs)[0]; k = int(round(D * fs / 1000))
    return np.concatenate([y[k:], np.full(k, np.nan)]), D
bw_s, D_bw = shifted(bw_rt); kf_s, D_kf = shifted(kf_fl)
m = (t > c - 0.45) & (t < c + 0.25)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.4), sharey=True)
for ax, (ys, col, nm, D) in zip(axs, ((bw_s, C_BW, "실시간 Butterworth", D_bw), (kf_s, C_KF, "고정지연 칼만 (17 ms 기다림)", D_kf))):
    ax.plot(t[m] - c, off[m], color=C_OFF, lw=3.2, label="기준: 녹화 후(사후) 결과")
    ax.plot(t[m] - c, ys[m], "--" if col == C_KF else "-", color=col, lw=2.5, label=f"{nm}\n(늦어진 {D:.0f} ms만큼 당겨서 겹침)")
    ax.fill_between(t[m] - c, off[m], ys[m], color=col, alpha=.18)
    rm = np.sqrt(np.nanmean((ys[m] - off[m]) ** 2))
    ax.text(0.02, 180, f"모양 차이\n{rm:.1f} 도/초", color=col, fontsize=16, weight="bold")
    ax.set_xlabel("시간 (초)"); ax.grid(alpha=.25); ax.legend(fontsize=11.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2))
axs[0].set_ylabel("정강이 회전 속도 (도/초)")
axs[0].set_title(f"① 실시간 Butterworth: {D_bw:.0f} ms 늦고, 모양 차이 큼", fontsize=15, color=C_BW)
axs[1].set_title(f"② 고정지연 칼만: {D_kf:.0f} ms 늦고, 모양 차이 1/3", fontsize=15, color=C_KF)
save(fig, "G4_compare_A.png")

# ----------------------------------------------------------------- G5 (B) 일부러 잡음을 넣는다
rng = np.random.default_rng(3)
mm = (t > c - 0.5) & (t < c + 0.3); tt = t[mm] - c; truth = off[mm]
noise = 5 * rng.standard_normal(mm.sum())
imp = 80 * np.exp(-np.clip(tt - 0.0, 0, None) / 0.03) * np.sin(2 * np.pi * 30 * np.clip(tt, 0, None)) * (tt > 0)
noisy = truth + noise + imp
fl = F.kalman_family(off + 0, fs, q, 1.0, (0,))[0]  # 자리채움
xs = np.concatenate([off[: np.where(mm)[0][0]], noisy, off[np.where(mm)[0][-1] + 1:]])
kfn = F.kalman_family(xs, fs, q, 1.0, ("rts",))["rts"][mm]
fig, axs = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
axs[0].plot(tt, truth, color=C_OFF, lw=2.5); axs[0].set_title("① 정답 파형 (실제 걸음)", fontsize=15)
axs[1].plot(tt, noisy, color=C_RAW, lw=1.6); axs[1].plot(tt, truth, color=C_OFF, lw=1, alpha=.4)
axs[1].set_title("② 일부러 잡음 · 착지 충격을 더함", fontsize=15)
axs[2].plot(tt, truth, color=C_OFF, lw=2.5, label="정답"); axs[2].plot(tt, kfn, "--", color=C_KF, lw=2.2, label="필터 결과")
axs[2].set_title("③ 필터가 정답을 얼마나 되찾나", fontsize=15); axs[2].legend(fontsize=12, frameon=False)
for a in axs:
    a.set_xlabel("시간 (초)"); a.grid(alpha=.25)
axs[0].set_ylabel("회전 속도 (도/초)")
save(fig, "G5_inject_B.png")

# ----------------------------------------------------------------- G6 결과 곡선 (A / B)
def curve_plot(curves, thr, ytxt, fname, star, notes):
    fig, ax = plt.subplots(figsize=(9, 5.0))
    ax.axhspan(0, thr, color="#2e8b57", alpha=.08)
    ax.axhline(thr, color="#2e8b57", lw=1.2, ls="--")
    ax.text(103, thr * 0.3, "사후 필터만큼\n정확한 영역", color="#2e8b57", fontsize=13, ha="right", weight="bold")
    for name, (rt, fl, col) in curves.items():
        ax.plot(fl[:, 0], fl[:, 1], "s-", color=col, lw=2.4, ms=7, label=f"{name} 고정지연\n(기다리는 시간을 늘려 가며)")
        ax.plot(*rt, "o", color=col, ms=14, mfc="white", mew=3, label=f"{name} 실시간")
    for txt, xy, xyt, col in notes:
        ax.annotate(txt, xy=xy, xytext=xyt, fontsize=13, color=col, weight="bold", arrowprops=dict(arrowstyle="->", color=col, lw=2))
    ax.set(xlabel="늦어지는 시간 (ms)  ← 빠름 · 느림 →", ylabel=ytxt, xlim=(-3, 105))
    ax.set_ylim(0, None); ax.grid(alpha=.25); ax.legend(fontsize=11, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    save(fig, fname)

dfA = pd.read_csv(os.path.join(ROOT, "results/A_real/metrics.csv"))
gA = dfA[(dfA.fc == 10) & dfA.speed.isin(("SLOW", "FAST"))]   # 본 분석 12 신호 (2 · 4 km/h)
cvA = {}
for fam, ko, col in (("Butterworth", "Butterworth", C_BW), ("1euro", "1€", C_1E), ("Kalman", "칼만", C_KF)):
    rt = gA[(gA.family == fam) & (gA.timing == "causal")][["lat", "rmse_common"]].median().values
    fl = gA[(gA.family == fam) & (gA.timing == "fixed-lag")].groupby("d")[["lat", "rmse_common"]].median().sort_index().values
    cvA[ko] = (rt, fl, col)
thrA = 0.3 * gA[gA.name == "raw"].rmse_common.median()
kf2 = gA[gA.name == "KF fixed-lag d=2"][["lat", "rmse_common"]].median().values
bwr = cvA["Butterworth"][0]
curve_plot(cvA, thrA, "사후 결과와의 모양 차이 (도/초) — 작을수록 정확", "G6_result_A.png", None,
           [("칼만: 19 ms 늦으면\n사후만큼 정확해짐", tuple(kf2), (38, 2.9), C_KF),
            ("실시간 Butterworth:\n24 ms 늦는데도 부정확", tuple(bwr), (45, 3.9), C_BW)])

src = os.path.join(ROOT, "study/results")
import glob, re
frs = []
for f in glob.glob(os.path.join(src, "latency_ALL_inject_mid_s*/curves.csv")):
    dd = pd.read_csv(f); dd["seed"] = int(re.search(r"_s(\d)", f).group(1)); frs.append(dd)
mid = pd.concat(frs)
mid = mid[mid.signal.str.contains("WALK_SLOW|WALK_FAST")]   # 본 분석 12 신호
rtm = mid[mid["mode"] != "offline"]
best = rtm.loc[rtm.groupby(["signal", "seed", "family", "d"]).rmse_aligned.idxmin()]
env = best.groupby(["family", "d"])[["D_ms", "rmse_aligned"]].median().reset_index()
thrB = mid[mid["mode"] == "offline"].groupby(["signal", "seed"]).rmse_aligned.min().median() * 1.1
cvB = {}
for fam, ko, col in (("butter", "Butterworth", C_BW), ("oneeuro", "1€", C_1E), ("kalman", "칼만", C_KF)):
    e = env[env.family == fam].sort_values("d")
    cvB[ko] = (e[e.d == 0][["D_ms", "rmse_aligned"]].values[0], e[(e.d > 0) & (e.D_ms < 110)][["D_ms", "rmse_aligned"]].values, col)
k1 = cvB["칼만"][1][0]; b2 = cvB["Butterworth"][1][1]
fig_notes = [("칼만: 9 ms 늦으면\n사후만큼 정확해짐", tuple(k1), (30, 4.9), C_KF),
             ("Butterworth: 약 12–17 ms\n(실시간도 일부 도달)", tuple(cvB["Butterworth"][0]), (45, 4.5), C_BW)]
fig, ax = plt.subplots(figsize=(9, 5.0))
ax.axhspan(3.0, thrB, color="#2e8b57", alpha=.08); ax.axhline(thrB, color="#2e8b57", lw=1.2, ls="--")
ax.text(103, 3.15, "사후 필터만큼\n정확한 영역", color="#2e8b57", fontsize=13, ha="right", weight="bold")
for name, (rt, fl, col) in cvB.items():
    ax.plot(fl[:, 0], fl[:, 1], "s-", color=col, lw=2.4, ms=7, label=f"{name} 고정지연\n(기다리는 시간을 늘려 가며)")
    ax.plot(*rt, "o", color=col, ms=14, mfc="white", mew=3, label=f"{name} 실시간")
for txt, xy, xyt, col in fig_notes:
    ax.annotate(txt, xy=xy, xytext=xyt, fontsize=13, color=col, weight="bold", arrowprops=dict(arrowstyle="->", color=col, lw=2))
ax.set(xlabel="늦어지는 시간 (ms)  ← 빠름 · 느림 →", ylabel="정답과의 차이 (도/초) — 작을수록 정확", xlim=(-3, 105), ylim=(3.0, 6.4))
ax.grid(alpha=.25); ax.legend(fontsize=11, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0))
save(fig, "G6_result_B.png")

# ----------------------------------------------------------------- G7 앨리어싱 개념 + 우리 자료
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw=dict(width_ratios=[1.5, 1]))
tc = np.linspace(0, 0.5, 5000); ts = np.arange(0, 0.5, 0.01)
axs[0].plot(tc, np.sin(2 * np.pi * 104 * tc), color="#c8ccd2", lw=0.8, label="실제: 아주 빠른 진동 (1초에 104번)")
axs[0].plot(ts, np.sin(2 * np.pi * 104 * ts), "o-", color=C_RED, lw=2.2, ms=6, label="1초에 100번만 재면 → 느린 파도로 보임 (가짜)")
axs[0].set(xlabel="", yticks=[], title="빠른 진동을 느리게 재면 '가짜 느린 신호'가 생긴다")
axs[0].legend(fontsize=12, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=1)
vals = [40]   # 12 신호 감소율 중앙값 39.5 % (22–52 %), results/alias_12/alias.md
axs[1].bar([0, 1], [100, 60], color=["#c8ccd2", C_KF], width=0.6)
axs[1].set_xticks([0, 1]); axs[1].set_xticklabels(["그냥 줄여서 기록", "먼저 거르고\n줄여서 기록"])
axs[1].set(ylabel="남는 오차 (그냥 줄인 경우 = 100)", ylim=(0, 115), title="우리 보행 자료 (12 기록)")
axs[1].text(1, 64, "약 40 % 감소", ha="center", fontsize=16, weight="bold", color=C_KF)
fig.tight_layout()
save(fig, "G7_prefilter.png")
print("done")


# ----------------------------------------------------------------- G9 (합본) 두 가지 비교 방법 (뒤꿈치 닿는 순간 근처 확대)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
m = (t > c - 0.12) & (t < c + 0.16)
a = axs[0]
a.plot(t[m] - c, off[m], color=C_OFF, lw=3.2, label="기준 = 녹화 후 결과")
a.plot(t[m] - c, bw_rt[m], color=C_BW, lw=2.4, label="실시간 Butterworth")
a.plot(t[m] - c, kf_fl[m], "--", color=C_KF, lw=2.6, label="고정지연 칼만 (17 ms 기다림)")
e0 = hs_of(off); ys = [-150, -168]
for y_, col, lab, yv in ((bw_rt, C_BW, "실시간 Butterworth", ys[0]), (kf_fl, C_KF, "고정지연 칼만", ys[1])):
    e = hs_of(y_)
    a.plot(e - c, np.interp(e, t, y_), "o", ms=11, color=col, mec="white", mew=2, zorder=5)
    a.annotate("", xy=(e - c, yv), xytext=(e0 - c, yv), arrowprops=dict(arrowstyle="->", color=col, lw=2.2))
    a.text(e - c + 0.005, yv, f"{1000 * (e - e0):.0f} ms 늦음", color=col, fontsize=13, weight="bold", va="center")
a.plot(e0 - c, np.interp(e0, t, off), "o", ms=11, color=C_OFF, mec="white", mew=2, zorder=5)
a.axvline(e0 - c, color="#999", lw=1, ls=":")
a.set_ylim(-180, 80)
a.set_title("방법 ①  측정한 신호 그대로\n기준 = 녹화 후 결과 → 얼마나 늦고, 모양이 얼마나 다른가", fontsize=14)
a.set_ylabel("정강이 회전 속도 (도/초)")
mm2 = (t > c - 0.12) & (t < c + 0.16); tt2 = t[mm2] - c
rng2 = np.random.default_rng(3)
noisy2 = off[mm2] + 5 * rng2.standard_normal(mm2.sum()) + \
    80 * np.exp(-np.clip(tt2 - 0.0, 0, None) / 0.03) * np.sin(2 * np.pi * 30 * np.clip(tt2, 0, None)) * (tt2 > 0)
xs2 = off.copy(); xs2[mm2] = noisy2
kfn2 = F.kalman_family(xs2, fs, q, 1.0, (2,))[2]
kfn2s = np.concatenate([kfn2[2:], [np.nan, np.nan]])[mm2]
b = axs[1]
b.plot(tt2, noisy2, color=C_RAW, lw=1.8, label="일부러 잡음 · 착지 충격을 넣은 신호")
b.plot(tt2, off[mm2], color=C_OFF, lw=3.2, label="기준 = 잡음 넣기 전 정답")
b.plot(tt2, kfn2s, "--", color=C_KF, lw=2.6, label="고정지연 칼만 결과 (늦어진 만큼 당김)")
b.set_title("방법 ②  일부러 잡음을 넣고\n기준 = 잡음 넣기 전 정답 → 필터가 정답을 되찾나", fontsize=14)
for ax in axs:
    ax.set_xlabel("시간 (초, 0 = 발 센서가 알려 준 뒤꿈치 닿는 순간)"); ax.grid(alpha=.25)
    ax.legend(fontsize=11.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22))
save(fig, "G9_two_methods.png")

# ----------------------------------------------------------------- G8 (합본) 두 결과 나란히
fig, axs = plt.subplots(1, 2, figsize=(13, 5.0))
for ax, cv, thr, ylo, title, ylab, fr in ((axs[0], cvA, thrA, 0, "방법 ①  측정한 신호 그대로", "녹화 후 결과와의 모양 차이 (도/초)", 0.45),
                                     (axs[1], cvB, thrB, 3.0, "방법 ②  일부러 잡음을 넣고 (중간 세기)", "정답과의 차이 (도/초)", 0.04)):
    ax.axhspan(ylo, thr, color="#2e8b57", alpha=.09); ax.axhline(thr, color="#2e8b57", lw=1.2, ls="--")
    ax.text(102, ylo + (thr - ylo) * fr, "녹화 후만큼\n정확한 영역", color="#2e8b57", fontsize=13, ha="right", weight="bold")
    for name, (rt, fl, col) in cv.items():
        ax.plot(fl[:, 0], fl[:, 1], "s-", color=col, lw=2.4, ms=7, label=f"{name}: 조금 기다리는 방식 (기다림을 늘려 가며)")
        ax.plot(*rt, "o", color=col, ms=13, mfc="white", mew=3, label=f"{name}: 실시간")
    ax.set(xlabel="늦어지는 시간 (ms)", ylabel=ylab + "\n", xlim=(-3, 105), title=title)
    ax.set_ylim(ylo, None); ax.grid(alpha=.25)
axs[0].annotate("칼만 19 ms", xy=tuple(kf2), xytext=(32, 2.6), fontsize=15, color=C_KF, weight="bold", arrowprops=dict(arrowstyle="->", color=C_KF, lw=2.2))
axs[1].annotate("칼만 9 ms", xy=tuple(k1), xytext=(30, 4.9), fontsize=15, color=C_KF, weight="bold", arrowprops=dict(arrowstyle="->", color=C_KF, lw=2.2))
axs[1].set_ylim(3.0, 6.4)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, fontsize=11.5, frameon=False, bbox_to_anchor=(0.5, -0.1))
fig.tight_layout(rect=(0, 0.06, 1, 1))
save(fig, "G8_results_both.png")
print("merged figs done")


# ----------------------------------------------------------------- G10 방법 ① 한 칸 (템플릿판 6장)
fig, ax = plt.subplots(figsize=(9.2, 5.2))
ax.axhspan(0, thrA, color="#2e8b57", alpha=.09); ax.axhline(thrA, color="#2e8b57", lw=1.2, ls="--")
ax.text(102, thrA * 0.45, "녹화 후만큼\n정확한 영역", color="#2e8b57", fontsize=14, ha="right", weight="bold")
for name, (rt, fl, col) in cvA.items():
    ax.plot(fl[:, 0], fl[:, 1], "s-", color=col, lw=2.6, ms=8, label=f"{name}: 조금 기다리는 방식")
    ax.plot(*rt, "o", color=col, ms=14, mfc="white", mew=3, label=f"{name}: 실시간")
ax.annotate("칼만: 19 ms 늦으면\n녹화 후만큼 정확", xy=tuple(kf2), xytext=(0, 0.22), fontsize=15, color=C_KF, weight="bold",
            arrowprops=dict(arrowstyle="->", color=C_KF, lw=2.2))
ax.annotate("실시간 Butterworth:\n24 ms 늦는데도 부정확", xy=tuple(bwr), xytext=(45, 3.7), fontsize=14, color=C_BW, weight="bold",
            arrowprops=dict(arrowstyle="->", color=C_BW, lw=2))
ax.set(xlabel="늦어지는 시간 (ms)", ylabel="녹화 후 결과와의 모양 차이 (도/초)", xlim=(-3, 105), ylim=(0, None))
ax.grid(alpha=.25)
ax.legend(fontsize=11.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3)
save(fig, "G10_result_A_single.png")
print("G10 done")


# ----------------------------------------------------------------- G9a / G9b 방법 설명 (결과 장마다 한 칸씩)
fig, a = plt.subplots(figsize=(6.4, 4.3))
m = (t > c - 0.12) & (t < c + 0.16)
a.plot(t[m] - c, off[m], color=C_OFF, lw=3.2, label="기준 = 녹화 후 결과")
a.plot(t[m] - c, bw_rt[m], color=C_BW, lw=2.4, label="실시간 Butterworth")
a.plot(t[m] - c, kf_fl[m], "--", color=C_KF, lw=2.6, label="고정지연 칼만 (17 ms 기다림)")
e0 = hs_of(off)
for y_, col, yv in ((bw_rt, C_BW, -150), (kf_fl, C_KF, -170)):
    e = hs_of(y_)
    a.plot(e - c, np.interp(e, t, y_), "o", ms=10, color=col, mec="white", mew=2, zorder=5)
    a.annotate("", xy=(e - c, yv), xytext=(e0 - c, yv), arrowprops=dict(arrowstyle="->", color=col, lw=2.2))
    a.text(e - c + 0.005, yv, f"{1000 * (e - e0):.0f} ms 늦음", color=col, fontsize=13, weight="bold", va="center")
a.plot(e0 - c, np.interp(e0, t, off), "o", ms=10, color=C_OFF, mec="white", mew=2, zorder=5)
a.axvline(e0 - c, color="#999", lw=1, ls=":")
a.set(ylim=(-185, 80), xlabel="시간 (초, 0 = 뒤꿈치 닿는 순간)", ylabel="정강이 회전 속도 (도/초)")
a.grid(alpha=.25); a.legend(fontsize=11, frameon=False, loc="upper right")
save(fig, "G9a_method1.png")

fig, b = plt.subplots(figsize=(6.4, 4.3))
b.plot(tt2, noisy2, color=C_RAW, lw=1.8, label="잡음 · 착지 충격을 일부러 넣은 신호")
b.plot(tt2, off[mm2], color=C_OFF, lw=3.2, label="기준 = 잡음 넣기 전 정답")
b.plot(tt2, kfn2s, "--", color=C_KF, lw=2.6, label="고정지연 칼만 결과")
b.set(xlabel="시간 (초, 0 = 뒤꿈치 닿는 순간)", ylabel="정강이 회전 속도 (도/초)")
b.grid(alpha=.25); b.legend(fontsize=11, frameon=False, loc="upper right")
save(fig, "G9b_method2.png")

# ----------------------------------------------------------------- G11 방법 ② 결과 한눈에 (필터 3 × 잡음 3)
import study_B as SB
dfB = SB.load(); dcB = SB.dstar(dfB, "common")
NB = dfB.signal.nunique()
fams = [("butter", "Butterworth", C_BW), ("oneeuro", "1€", C_1E), ("kalman", "칼만", C_KF)]
levs = [("low", "약한 잡음"), ("mid", "중간 잡음"), ("high", "센 잡음")]
fig, ax = plt.subplots(figsize=(9.2, 5.2))
ax.set_xlim(0, 3.6); ax.set_ylim(0, 3.55); ax.axis("off")
for j, (fk, fn, col) in enumerate(fams):
    ax.text(0.6 + j + 0.5, 3.3, fn, ha="center", va="center", fontsize=19, weight="bold", color=col)
for i, (lk, ln) in enumerate(levs):
    y0 = 2.1 - i * 1.0
    ax.text(0.5, y0 + 0.45, ln, ha="right", va="center", fontsize=16, weight="bold", color="#3d4756")
    for j, (fk, fn, col) in enumerate(fams):
        v = dcB[(dcB.level == lk) & (dcB.family == fk)].dstar.values; fin = np.isfinite(v); n = int(fin.sum())
        ok = n >= len(v) / 2
        best = ok and fk == "kalman"
        ax.add_patch(FancyBboxPatch((0.66 + j, y0 + 0.06), 0.88, 0.78, boxstyle="round,pad=0.0,rounding_size=0.06",
                                    fc="#e8f3ec" if ok else "#f1f2f4", ec=C_KF if best else ("#9fcfb2" if ok else "#d5d9de"), lw=3 if best else 1.5))
        if ok:
            ax.text(1.1 + j, y0 + 0.52, f"{np.median(v[fin]):.0f} ms", ha="center", va="center", fontsize=24, weight="bold", color="#1e6b41")
            ax.text(1.1 + j, y0 + 0.2, f"{n}/{len(v)} 기록 도달", ha="center", va="center", fontsize=12, color="#3d4756")
        else:
            ax.text(1.1 + j, y0 + 0.52, "못 미침", ha="center", va="center", fontsize=19, weight="bold", color="#8a919b")
            ax.text(1.1 + j, y0 + 0.2, f"{n}/{len(v)} 기록만 도달", ha="center", va="center", fontsize=12, color="#8a919b")
save(fig, "G11_result_B_grid.png")
print("G9a G9b G11 done", NB)
