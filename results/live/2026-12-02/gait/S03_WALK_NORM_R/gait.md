- 파일 1개, 출력 120.005 Hz, 참값 HS 82개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_NORM_R.csv +57 / +17

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +5.5 | 8.4 | 1.6 | -4.0 ± 41.8 | 0.0 | 2.92 |  |
| Butterworth | causal | BW causal fc=10 | +24.8 | 7.8 | 0.6 | +15.0 ± 28.1 | 23.3 | 2.28 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +13.7 | 8.7 | 1.5 | +4.0 ± 41.5 | 8.3 | 2.73 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +20.6 | 8.6 | 1.1 | +10.2 ± 34.6 | 16.7 | 1.95 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.8 | 8.3 | 0.9 | +17.9 ± 30.6 | 25.0 | 1.29 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.4 | 7.8 | 0.6 | +25.0 ± 29.7 | 33.3 | 0.98 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.5 | 7.4 | 0.1 | +41.2 ± 27.5 | 50.0 | 1.51 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.2 | 6.2 | 0.5 | +60.4 ± 28.1 | 66.7 | 1.86 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.4 | 6.0 | 0.9 | +78.8 ± 30.8 | 83.3 | 1.74 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +100.4 | 5.6 | 1.0 | +101.8 ± 32.9 | 100.0 | 1.49 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 7.4 | 0.0 | -0.0 ± 37.7 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.2 | 9.0 | 1.7 | +8.0 ± 30.2 | 7.2 | 2.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +12.1 | 8.4 | 1.3 | +6.6 ± 35.0 | 8.9 | 2.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.8 | 8.1 | 0.9 | +10.8 ± 30.4 | 16.6 | 1.54 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.3 | 8.5 | 1.3 | +17.8 ± 29.6 | 24.8 | 1.53 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.7 | 8.6 | 1.3 | +25.5 ± 25.0 | 33.2 | 1.59 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +54.1 | 8.5 | 1.3 | +42.5 ± 24.2 | 49.9 | 1.60 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.7 | 8.4 | 1.2 | +58.6 ± 26.7 | 66.6 | 1.58 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.4 | 8.4 | 1.2 | +75.7 ± 26.9 | 83.3 | 1.58 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.1 | 8.5 | 1.2 | +93.0 ± 26.9 | 100.0 | 1.58 |  |
| 1euro | offline | 1€ fwd-bwd | +4.1 | 8.5 | 1.2 | -7.1 ± 26.9 | 0.0 | 1.57 |  |
| Kalman | causal | KF | +8.0 | 8.2 | 1.3 | -4.2 ± 34.7 | 0.0 | 3.75 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +12.4 | 8.4 | 1.1 | +2.3 ± 34.9 | 8.6 | 1.56 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.9 | 8.1 | 0.7 | +9.5 ± 29.1 | 16.8 | 0.76 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.4 | 7.8 | 0.6 | +17.8 ± 29.7 | 25.2 | 0.75 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.2 | 7.9 | 0.6 | +25.8 ± 29.1 | 33.5 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.0 | 7.6 | 0.3 | +41.9 ± 33.2 | 50.0 | 0.28 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.8 | 7.4 | 0.0 | +66.1 ± 38.7 | 66.7 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 7.3 | 0.0 | +82.9 ± 38.3 | 83.3 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 7.3 | 0.0 | +99.7 ± 38.2 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | +0.3 | 7.3 | 0.0 | -0.2 ± 38.1 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.9 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 328.0, p = 9.8e-70 (보폭 82개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 1.5e-14
- 1€ causal vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 1.1e-14
- KF vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 7.3e-15
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 3.7e-15
