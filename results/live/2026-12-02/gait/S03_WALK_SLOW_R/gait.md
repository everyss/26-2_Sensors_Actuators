- 파일 1개, 출력 120.005 Hz, 참값 HS 67개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_SLOW_R.csv +51 / +48

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +5.3 | 9.0 | 1.6 | -28.9 ± 92.1 | 0.0 | 2.56 |  |
| Butterworth | causal | BW causal fc=10 | +25.0 | 9.5 | 0.7 | -35.2 ± 104.8 | 23.3 | 1.69 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +13.6 | 9.4 | 1.7 | -54.8 ± 100.4 | 8.3 | 2.39 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +21.0 | 9.4 | 1.4 | -46.9 ± 99.6 | 16.7 | 1.72 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.4 | 9.4 | 1.1 | -1.5 ± 90.5 | 25.0 | 1.13 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.9 | 9.3 | 0.7 | -31.2 ± 105.6 | 33.3 | 0.82 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.3 | 9.2 | 0.1 | -20.2 ± 102.4 | 50.0 | 1.21 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.4 | 9.1 | 0.5 | -8.5 ± 111.8 | 66.7 | 1.50 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.1 | 8.5 | 0.7 | +17.4 ± 105.6 | 83.3 | 1.43 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +98.9 | 7.9 | 1.0 | +35.0 ± 105.0 | 100.0 | 1.24 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 9.1 | 0.0 | +0.8 ± 78.2 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +9.9 | 9.5 | 2.0 | +7.6 ± 68.7 | 7.8 | 2.00 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +12.1 | 8.9 | 1.5 | +8.0 ± 60.2 | 9.2 | 1.82 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +20.4 | 9.3 | 0.9 | -48.2 ± 106.7 | 16.8 | 1.35 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.6 | 9.4 | 1.3 | -47.7 ± 96.2 | 24.9 | 1.33 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.9 | 9.4 | 1.3 | +9.3 ± 88.1 | 33.2 | 1.39 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +54.7 | 9.5 | 1.3 | +4.7 ± 98.3 | 49.9 | 1.42 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +71.1 | 9.3 | 1.3 | +2.7 ± 108.1 | 66.6 | 1.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.8 | 9.3 | 1.3 | +19.5 ± 108.0 | 83.3 | 1.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.5 | 9.3 | 1.3 | +36.1 ± 107.8 | 100.0 | 1.40 |  |
| 1euro | offline | 1€ fwd-bwd | +4.7 | 9.5 | 1.3 | -63.9 ± 107.7 | 0.0 | 1.40 |  |
| Kalman | causal | KF | +8.2 | 8.9 | 1.5 | -59.9 ± 109.3 | 0.0 | 3.19 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +12.6 | 9.4 | 1.3 | -6.5 ± 84.9 | 8.6 | 1.35 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.1 | 9.3 | 0.9 | -43.6 ± 104.8 | 16.9 | 0.64 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.7 | 9.6 | 0.6 | -39.0 ± 105.3 | 25.2 | 0.63 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.4 | 9.6 | 0.7 | -30.7 ± 104.7 | 33.5 | 0.57 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.1 | 9.2 | 0.3 | -14.1 ± 107.4 | 50.0 | 0.24 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 9.2 | 0.1 | +66.2 ± 68.4 | 66.7 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 9.2 | 0.1 | +82.9 ± 78.8 | 83.3 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.4 | 9.2 | 0.1 | +99.6 ± 63.2 | 100.0 | 0.08 | O |
| Kalman | offline | RTS | +0.4 | 9.2 | 0.1 | +0.7 ± 67.0 | 0.0 | 0.08 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.1 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 253.9, p = 9.4e-54 (보폭 66개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 6.6e-12
- 1€ causal vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 4.9e-12
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 3.3e-12
- KF vs 사후: Wilcoxon p = 6e-09, Holm 보정 p = 6e-09
