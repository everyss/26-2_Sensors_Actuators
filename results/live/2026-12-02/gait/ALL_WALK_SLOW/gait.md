- 파일 2개, 출력 120.005 Hz, 참값 HS 133개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_SLOW_L.csv +52 / +42; S03_WALK_SLOW_R.csv +51 / +48

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.7 | 9.1 | 2.2 | -13.1 ± 53.3 | 0.0 | 2.31 |  |
| Butterworth | causal | BW causal fc=10 | +24.7 | 9.0 | 0.8 | -6.1 ± 59.7 | 23.3 | 1.76 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +13.0 | 9.2 | 2.1 | -22.0 ± 57.7 | 8.3 | 2.15 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +20.1 | 9.2 | 1.6 | -14.1 ± 57.1 | 16.7 | 1.53 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.8 | 8.7 | 1.1 | +12.3 ± 52.4 | 25.0 | 1.01 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.5 | 8.8 | 0.7 | +1.1 ± 59.9 | 33.3 | 0.79 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.1 | 8.4 | 0.2 | +13.9 ± 58.5 | 50.0 | 1.22 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.6 | 8.6 | 0.7 | +27.6 ± 63.0 | 66.7 | 1.51 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.6 | 8.1 | 1.0 | +48.8 ± 60.2 | 83.3 | 1.41 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.5 | 7.7 | 1.3 | +66.2 ± 60.0 | 100.0 | 1.19 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 8.4 | 0.0 | +0.4 ± 46.4 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +9.2 | 9.5 | 2.4 | +9.4 ± 41.8 | 7.8 | 1.91 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +11.2 | 8.9 | 1.7 | +9.1 ± 37.2 | 9.1 | 1.69 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.7 | 9.0 | 1.1 | -16.0 ± 60.6 | 16.8 | 1.24 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.1 | 9.0 | 1.6 | -11.8 ± 55.1 | 24.9 | 1.24 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.0 | 9.2 | 1.6 | +21.2 ± 51.0 | 33.2 | 1.31 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +54.2 | 9.0 | 1.5 | +27.6 ± 56.2 | 49.9 | 1.34 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.7 | 8.9 | 1.5 | +35.1 ± 61.1 | 66.6 | 1.33 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.4 | 8.9 | 1.5 | +51.8 ± 61.1 | 83.3 | 1.33 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.1 | 8.9 | 1.5 | +68.4 ± 61.0 | 100.0 | 1.33 |  |
| 1euro | offline | 1€ fwd-bwd | +4.2 | 9.0 | 1.5 | -31.5 ± 60.9 | 0.0 | 1.32 |  |
| Kalman | causal | KF | +7.6 | 9.0 | 1.8 | -26.9 ± 61.7 | 0.0 | 2.99 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.8 | 8.9 | 1.6 | +2.2 ± 49.6 | 8.6 | 1.24 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.8 | 8.9 | 1.0 | -13.1 ± 59.6 | 16.8 | 0.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.5 | 9.0 | 0.7 | -6.7 ± 59.9 | 25.2 | 0.60 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.2 | 9.1 | 0.7 | +1.6 ± 59.6 | 33.5 | 0.54 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.2 | 8.6 | 0.3 | +18.0 ± 60.9 | 50.0 | 0.22 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 8.4 | 0.0 | +66.4 ± 41.4 | 66.7 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 8.4 | 0.1 | +83.1 ± 46.6 | 83.3 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 8.4 | 0.1 | +99.9 ± 38.8 | 100.0 | 0.07 | O |
| Kalman | offline | RTS | +0.3 | 8.4 | 0.1 | +0.3 ± 40.7 | 0.0 | 0.07 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.8 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 505.9, p = 3.5e-108 (보폭 132개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 2.1e-23, Holm 보정 p = 8.4e-23
- 1€ causal vs 사후: Wilcoxon p = 2.1e-23, Holm 보정 p = 6.3e-23
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 2.1e-23, Holm 보정 p = 4.2e-23
- KF vs 사후: Wilcoxon p = 1.1e-19, Holm 보정 p = 1.1e-19
