"""3장 발표 영상(그래프만): 실시간 Butterworth vs 고정지연 칼만, 실제 기록 한 걸음.

자료 = results/video_brief/signal_S03_FAST_R.csv, events_S03_FAST_R.csv (export_video_data.py)
  - 곡선은 '그 시각에 나온 값'이라, 시간축에 그대로 그리면 필터가 늦는 만큼 오른쪽으로 밀려 보인다.
  - 회색 = 녹화 후 결과(기준, 미래까지 다 본 결과). 처음부터 전체를 옅게 보여 준다.
  - 뒤꿈치 닿는 순간(두 번째 걸음) 앞뒤 0.6초를 5배 느리게 재생, 끝에서 몇 ms 늦었는지 표시.

  python make_fixed_lag_video.py   → results/video_brief/fixed_lag_graph.mp4
"""
import os
import shutil
import subprocess
import tempfile

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "results", "video_brief")
OUT = os.path.join(SRC, "fixed_lag_graph.mp4")
FPS, SLOW, HALF = 30, 5.0, 0.6          # 30 fps, 5배 느리게, 뒤꿈치 앞뒤 0.6초
INTRO, OUTRO = 0.8, 3.5                 # 시작 · 끝 멈춤 (초)
W, H, DPI = 1920, 1080, 120

plt.rcParams.update({"font.family": "NanumBarunGothic", "axes.unicode_minus": False})
NAVY, GRAY, BLUE, GREEN, RED = "#16202E", "#B9BFC8", "#1F5FAD", "#2E8B57", "#C00000"

sig = pd.read_csv(os.path.join(SRC, "signal_S03_FAST_R.csv"))
ev = pd.read_csv(os.path.join(SRC, "events_S03_FAST_R.csv")).iloc[1]     # 가운데 걸음
c = ev.offline_s
t0, t1 = c - HALF, c + HALF
s = sig[(sig.t_s >= t0 - 0.05) & (sig.t_s <= t1 + 0.05)]
t = s.t_s.values
ylo, yhi = s[["offline", "rt_butter", "fl_kalman_d2"]].values.min() - 75, s[["offline", "rt_butter", "fl_kalman_d2"]].values.max() + 20

PANELS = [("실시간 Butterworth", "rt_butter", BLUE, ev.rt_butter_s, ev.rt_butter_late_vs_offline_ms),
          ("고정지연 칼만", "fl_kalman_d2", GREEN, ev.fl_kalman_d2_s, ev.fl_kalman_d2_late_vs_offline_ms)]


def frame(now, show_result):
    fig, axs = plt.subplots(2, 1, figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.subplots_adjust(left=0.06, right=0.97, top=0.93, bottom=0.07, hspace=0.32)
    for ax, (title, col, color, hs_t, late) in zip(axs, PANELS):
        ax.plot(t, s.offline, color=GRAY, lw=3, zorder=1)
        m = t <= now
        ax.fill_between(t[m], s.offline.values[m], s[col].values[m], color=color, alpha=0.18, lw=0, zorder=2)
        ax.plot(t[m], s[col].values[m], color=color, lw=5, zorder=3)
        ax.axvline(c, color=NAVY, ls=(0, (4, 4)), lw=1.5, alpha=0.6, zorder=0)
        if t0 < now < t1:
            ax.axvline(now, color=NAVY, lw=2.5, zorder=4)
        ax.set_xlim(t0, t1); ax.set_ylim(ylo, yhi)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.text(0.0, 1.04, title, transform=ax.transAxes, fontsize=30, fontweight="bold", color=color, va="bottom")
        if show_result:
            y_hs = np.interp(hs_t, t, s[col].values)
            y_ref = np.interp(c, t, s.offline.values)
            ax.plot([c], [y_ref], "o", ms=14, color=GRAY, mec=NAVY, mew=2, zorder=5)
            ax.plot([hs_t], [y_hs], "o", ms=16, color=color, zorder=6)
            ax.text(hs_t + 0.015, y_hs - 0.06 * (yhi - ylo), f"{late:.0f} ms 늦게 알아챔", fontsize=28, fontweight="bold",
                    color=color, va="top")
    axs[0].text(c, yhi, " 뒤꿈치 닿음", fontsize=18, color="#7F8794", va="top")
    axs[0].text(1.0, 1.04, "회색 = 녹화 후 결과(기준)", transform=axs[0].transAxes, fontsize=20, color="#7F8794",
                ha="right", va="bottom")
    return fig


tmp = tempfile.mkdtemp()
n_play = int(round((t1 - t0) * SLOW * FPS))
times = [t0] * int(INTRO * FPS) + list(np.linspace(t0, t1, n_play))
k = 0
for now in times:
    fig = frame(now, False); fig.savefig(os.path.join(tmp, f"{k:05d}.png")); plt.close(fig); k += 1
fig = frame(t1 + 1, True); last = os.path.join(tmp, f"{k:05d}.png"); fig.savefig(last); plt.close(fig)
for _ in range(int(OUTRO * FPS) - 1):
    k += 1; shutil.copy(last, os.path.join(tmp, f"{k:05d}.png"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", OUT], check=True)
shutil.copy(last, OUT.replace(".mp4", "_poster.png"))
shutil.rmtree(tmp)
print("saved", OUT, f"{(k + 1) / FPS:.1f} s")
