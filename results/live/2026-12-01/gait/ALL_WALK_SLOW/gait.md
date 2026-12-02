- 파일 4개, 출력 120.005 Hz, 참값 HS 289개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_SLOW_L.csv +60 / -66; S01_WALK_SLOW_R.csv +68 / -111; S02_WALK_SLOW_2_L.csv +44 / -1; S02_WALK_SLOW_2_R.csv +52 / +4

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +5.7 | 10.5 | 2.0 | +5.2 ± 17.1 | 0.0 | 2.99 |  |
| Butterworth | causal | BW causal fc=10 | +24.9 | 9.3 | 0.9 | +22.2 ± 16.2 | 23.4 | 1.94 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +13.7 | 10.4 | 1.9 | +13.3 ± 17.3 | 8.3 | 2.80 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +20.8 | 9.9 | 1.6 | +19.8 ± 17.8 | 16.7 | 2.01 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.9 | 9.5 | 1.2 | +23.8 ± 17.3 | 25.0 | 1.32 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.4 | 9.1 | 0.7 | +31.4 ± 17.4 | 33.3 | 0.95 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.1 | 8.8 | 0.1 | +47.4 ± 16.3 | 50.0 | 1.41 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.0 | 8.4 | 0.7 | +63.2 ± 15.4 | 66.7 | 1.77 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.3 | 8.3 | 1.2 | +80.2 ± 14.8 | 83.3 | 1.69 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.2 | 8.2 | 1.4 | +97.3 ± 14.5 | 100.0 | 1.50 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 8.7 | 0.0 | +0.0 ± 16.2 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.3 | 10.7 | 2.5 | +14.7 ± 14.8 | 7.2 | 2.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +12.3 | 10.1 | 1.8 | +13.2 ± 15.9 | 9.0 | 2.11 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.8 | 9.8 | 1.1 | +18.6 ± 15.8 | 16.7 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.4 | 10.2 | 1.7 | +23.2 ± 17.1 | 24.9 | 1.60 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.8 | 10.1 | 1.7 | +30.7 ± 17.6 | 33.2 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +54.3 | 10.0 | 1.5 | +46.4 ± 16.3 | 50.0 | 1.65 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +71.0 | 10.0 | 1.4 | +64.3 ± 16.7 | 66.7 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.6 | 10.0 | 1.5 | +81.0 ± 16.8 | 83.3 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.3 | 10.0 | 1.5 | +97.7 ± 17.0 | 100.0 | 1.64 |  |
| 1euro | offline | 1€ fwd-bwd | +4.3 | 10.0 | 1.5 | -2.2 ± 16.9 | 0.0 | 1.63 |  |
| Kalman | causal | KF | +8.1 | 10.3 | 1.8 | +2.7 ± 19.9 | 0.0 | 3.82 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +12.5 | 9.8 | 1.7 | +10.5 ± 16.8 | 8.6 | 1.61 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.1 | 9.3 | 1.1 | +17.5 ± 16.8 | 16.9 | 0.76 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.5 | 9.1 | 0.7 | +25.0 ± 16.4 | 25.2 | 0.74 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.3 | 9.2 | 0.9 | +33.5 ± 16.4 | 33.5 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.9 | 9.0 | 0.3 | +50.7 ± 15.8 | 50.0 | 0.28 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.7 | 8.6 | 0.1 | +66.8 ± 16.2 | 66.7 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.5 | 8.8 | 0.1 | +83.5 ± 16.2 | 83.3 | 0.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.2 | 8.8 | 0.1 | +100.1 ± 16.2 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | +0.2 | 8.8 | 0.1 | +0.0 ± 16.3 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.1 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 1132.9, p = 5.6e-244 (보폭 286개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.2e-48, Holm 보정 p = 4.7e-48
- 1€ causal vs 사후: Wilcoxon p = 1.2e-48, Holm 보정 p = 3.6e-48
- KF vs 사후: Wilcoxon p = 1.2e-48, Holm 보정 p = 2.4e-48
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.2e-48, Holm 보정 p = 1.2e-48
