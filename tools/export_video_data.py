"""발표 영상 의뢰용 자료 → results/video_brief/  (docs/05_video_brief.md 참고)

1. signal_S03_FAST_R.csv — 실제 한 기록(S03, 4 km/h, 오른쪽 정강이)의 연속 3걸음, 120 Hz
   열: t_s(시각), raw(센서 원신호), offline(녹화 후 결과 = 영위상 Butterworth 10 Hz),
       rt_butter / rt_kalman(실시간, 그 시각에 나온 값), fl_kalman_d2(고정지연 칼만 2칸 = 16.7 ms, 그 시각에 나온 값)
   모든 출력 열은 '그 시각에 화면에 그릴 수 있는 값'이다 (미래 값을 쓰지 않음, offline만 예외).
2. events_S03_FAST_R.csv — 같은 구간의 뒤꿈치 닿는 순간: 정답(발 센서)과 각 필터가 '알아챈' 시각
3. grid_reach.csv — 방법 ② 격자 영상용: 잡음 단계 × 필터 × 기다리는 시간(0–30 ms)마다
   '녹화 후만큼 정확'에 도달한 기록 수 (/12). 칸 색: 6개 이상이면 초록

  python export_video_data.py
"""
import os

import numpy as np
import pandas as pd

import filters as F
import logio
import study_B as SB

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "video_brief")
os.makedirs(OUT, exist_ok=True)

# 1–2. 실제 신호 3걸음
d, meta, fs = logio.load(os.path.join(ROOT, "results/live/2026-12-02/prepared/S03_WALK_FAST_R.csv"))
x, t = d["w"], d["t"]
q = F.kalman_q_for_cutoff(10, fs, 1.0, "rts")
off = F.butter_offline(x, 10, fs)
rt_bw = F.butter_causal(x, 10, fs)
kf = F.kalman_family(x, fs, q, 1.0, (0, 2))
hs_true = logio.events(d, 1)
c = hs_true[len(hs_true) // 2]
t0, t1 = c - 2.0, c + 1.2
m = (t >= t0) & (t <= t1)
pd.DataFrame(dict(t_s=np.round(t[m] - t0, 4), raw=x[m], offline=off[m], rt_butter=rt_bw[m],
                  rt_kalman=kf[0][m], fl_kalman_d2=kf[2][m])).round(3).to_csv(
    os.path.join(OUT, "signal_S03_FAST_R.csv"), index=False)

rows = []
for e in hs_true[(hs_true >= t0) & (hs_true <= t1)]:
    r = dict(truth_foot_s=round(e - t0, 4))
    for name, y in (("offline", off), ("rt_butter", rt_bw), ("rt_kalman", kf[0]), ("fl_kalman_d2", kf[2])):
        ev = F.detect_events(y, fs)["hs"] / fs
        k = ev[np.argmin(np.abs(ev - e))]
        r[name + "_s"] = round(k - t0, 4) if abs(k - e) < 0.25 else np.nan
    rows.append(r)
ev = pd.DataFrame(rows)
for name in ("rt_butter", "rt_kalman", "fl_kalman_d2"):
    ev[name + "_late_vs_offline_ms"] = ((ev[name + "_s"] - ev["offline_s"]) * 1000).round(1)
ev.to_csv(os.path.join(OUT, "events_S03_FAST_R.csv"), index=False)

# 3. 방법 ② 격자: 기다리는 시간별 도달 기록 수
dc = SB.dstar(SB.load(), "common")
out = []
for (lv, fam), g in dc.groupby(["level", "family"]):
    for w in range(0, 31):
        n = int((np.round(g.dstar) <= w).sum())   # 표시 숫자(반올림 ms)와 맞춤
        out.append(dict(noise=lv, family=SB.FAM[fam], wait_ms=w, reached=n, total=len(g), green=n >= len(g) / 2))
pd.DataFrame(out).to_csv(os.path.join(OUT, "grid_reach.csv"), index=False)
print(ev.to_string())
g = pd.DataFrame(out)
print(g[g.green].groupby(["noise", "family"]).wait_ms.min())
