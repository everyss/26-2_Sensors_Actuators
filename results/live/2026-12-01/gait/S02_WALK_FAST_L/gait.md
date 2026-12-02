- 파일 1개, 출력 120.005 Hz, 참값 HS 107개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_FAST_L.csv +38 / -17

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.6 | 3.2 | 1.3 | -7.0 ± 3.5 | 0.0 | 5.98 |  |
| Butterworth | causal | BW causal fc=10 | +23.9 | 2.3 | 0.4 | +20.6 ± 5.8 | 23.5 | 3.81 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.7 | 3.1 | 1.3 | +1.5 ± 3.5 | 8.3 | 5.58 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +18.7 | 2.8 | 1.1 | +10.5 ± 3.5 | 16.7 | 3.98 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.4 | 2.6 | 0.8 | +20.1 ± 4.1 | 25.0 | 2.60 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.4 | 2.3 | 0.5 | +29.5 ± 4.7 | 33.3 | 1.94 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.3 | 2.4 | 0.1 | +47.7 ± 5.4 | 50.0 | 3.12 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.2 | 2.1 | 0.5 | +65.6 ± 5.1 | 66.7 | 3.92 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.8 | 2.0 | 0.8 | +83.3 ± 4.9 | 83.3 | 3.75 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.1 | 2.0 | 1.0 | +101.0 ± 4.5 | 100.0 | 3.30 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 2.3 | 0.0 | +0.0 ± 5.6 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +6.2 | 3.2 | 1.3 | +4.2 ± 5.1 | 4.8 | 8.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.3 | 2.8 | 1.1 | +2.9 ± 4.3 | 8.5 | 4.36 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.1 | 3.0 | 1.1 | +11.4 ± 5.0 | 16.5 | 3.95 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +27.7 | 3.1 | 1.2 | +20.2 ± 4.8 | 24.9 | 3.98 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.0 | 3.0 | 1.2 | +28.4 ± 4.0 | 33.3 | 4.05 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.5 | 2.9 | 1.1 | +44.6 ± 3.6 | 50.0 | 4.06 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.1 | 2.9 | 1.1 | +62.2 ± 4.4 | 66.7 | 4.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +85.8 | 3.0 | 1.1 | +78.5 ± 4.0 | 83.3 | 4.00 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +102.5 | 3.0 | 1.1 | +95.2 ± 4.1 | 100.0 | 4.00 |  |
| 1euro | offline | 1€ fwd-bwd | +2.5 | 3.0 | 1.1 | -4.8 ± 4.1 | 0.0 | 4.00 |  |
| Kalman | causal | KF | +5.8 | 2.9 | 1.2 | -2.9 ± 2.7 | 0.0 | 8.10 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.3 | 2.7 | 1.0 | +4.4 ± 4.2 | 8.7 | 3.34 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +17.8 | 2.6 | 0.5 | +14.2 ± 5.3 | 16.9 | 1.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.7 | 2.3 | 0.4 | +22.9 ± 5.3 | 25.3 | 1.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.4 | 2.3 | 0.4 | +31.2 ± 5.7 | 33.6 | 1.44 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.9 | 2.4 | 0.1 | +50.0 ± 6.9 | 50.1 | 0.58 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 2.3 | 0.0 | +66.8 ± 5.6 | 66.7 | 0.17 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 2.3 | 0.0 | +83.0 ± 5.7 | 83.3 | 0.20 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 2.3 | 0.0 | +99.6 ± 5.5 | 100.0 | 0.18 | O |
| Kalman | offline | RTS | +0.3 | 2.3 | 0.0 | -0.6 ± 5.3 | 0.0 | 0.19 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **17.8 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 413.1, p = 4.1e-88 (보폭 107개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 1.1e-18
- 1€ causal vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 8.2e-19
- KF vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 5.5e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 2.7e-19
