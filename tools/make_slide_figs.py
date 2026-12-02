"""최종 발표 공통 그림 → results/slides_final/"""
import glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal as sg
from PIL import Image
import filters as F, logio
import analyze as AN

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "slides_final"); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 13, "axes.unicode_minus": False})

# C1: 한 보폭 — 실시간 / 고정지연 / 사후
d, meta, fs = logio.load(os.path.join(ROOT, "results/live/2026-12-02/prepared/S03_WALK_NORM_R.csv"))
x = d["w"]; t = d["t"]
q = F.kalman_q_for_cutoff(10, fs, 1.0, "rts")
ys = {"원신호": (x, "#9aa0a6", "-"), "실시간 Butterworth": (F.butter_causal(x, 10, fs), "#1f5fad", "-"),
      "고정지연 칼만 (17 ms 대기)": (F.shift_back(F.kalman_family(x, fs, q, 1.0, (2,))[2], 0), "#2e8b57", "--"),
      "사후 (영위상)": (F.butter_offline(x, 10, fs), "k", "-")}
hs = logio.events(d, 1); c = hs[len(hs) // 2]
m = (t > c - 0.75) & (t < c + 0.35)
fig, ax = plt.subplots(figsize=(8, 4.2))
for name, (y, col, ls) in ys.items():
    ax.plot(t[m] - c, y[m], ls, color=col, lw=2.6 if name.startswith("사후") else 2, label=name)
    ev = F.detect_events(y, fs)["hs"] / fs
    e = ev[np.argmin(np.abs(ev - c))] if len(ev) else None
    if e is not None and abs(e - c) < 0.2:
        ax.plot(e - c, np.interp(e, t, y), "o", color=col, ms=9, mec="white", mew=1.5)
ax.set(xlabel="시간 (s, 발 HS = 0)", ylabel="정강이 각속도 (deg/s)")
ax.axvline(0, color="#c00000", lw=1, ls=":"); ax.text(0.005, ax.get_ylim()[1] * 0.9, "발 HS", color="#c00000", fontsize=11)
ax.legend(fontsize=10, loc="upper left"); ax.grid(alpha=.3)
ax.set_title("S03 보통 속도, 오른쪽 정강이 한 보폭 (점 = 검출한 HS)", fontsize=12)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "figC1_stride.png"), dpi=200); plt.close(fig)

# C2: 다운샘플 앨리어싱 (14 신호, 120 → 30 Hz)
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "results/live/*/prepared/*.csv"))):
    d, meta, fs = logio.load(f); x = d["w"]; k = 4; fs2 = fs / k
    b, a = sg.butter(4, 0.8 * fs2 / 2, fs=fs)
    ref = sg.filtfilt(b, a, x)[::k]; naive = x[::k]
    aaf = sg.lfilter(b, a, x, zi=sg.lfilter_zi(b, a) * x[0])[0][::k]
    D = F.delay_and_rmse(aaf, ref, fs2)[0]; sh = int(round(D * fs2 / 1000))
    rows.append((os.path.basename(f)[:-4], np.sqrt(np.mean((naive - ref) ** 2)), np.sqrt(np.mean((aaf[sh:] - ref[:len(ref) - sh]) ** 2))))
r = np.array([[a, b] for _, a, b in rows])
fig, ax = plt.subplots(figsize=(5.2, 4.2))
for i in range(len(r)):
    ax.plot([0, 1], r[i], "-o", color="#bbbbbb", ms=5)
ax.plot([0, 1], np.median(r, 0), "-o", color="#d9572b", lw=3, ms=10, label="중앙값")
ax.set_xticks([0, 1]); ax.set_xticklabels(["솎아내기만\n(사전 필터 없음)", "사전 필터 후\n솎아내기"])
ax.set(ylabel="오차 (deg/s)", title=f"120 → 30 Hz 다운샘플 (14 신호)", xlim=(-.3, 1.3)); ax.grid(alpha=.3, axis="y")
red = 100 * (1 - r[:, 1] / r[:, 0])
ax.text(0.5, np.max(r) * 0.95, f"오차 {np.median(red):.0f} % 감소\n(범위 {red.min():.0f}–{red.max():.0f} %)", ha="center", fontsize=12)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "figC2_alias.png"), dpi=200); plt.close(fig)
print("alias reduction median %.0f%% range %.0f-%.0f%%" % (np.median(red), red.min(), red.max()))

# C3: 영상 검증 (study 그림 왼쪽 HS 패널 잘라내기)
im = Image.open(os.path.join(ROOT, "study/results/_final/fig5_video_events.png"))
w, h = im.size; im.crop((0, 0, int(w * 0.5), h)).save(os.path.join(OUT, "figC3_video_hs.png"))
print("ok")
