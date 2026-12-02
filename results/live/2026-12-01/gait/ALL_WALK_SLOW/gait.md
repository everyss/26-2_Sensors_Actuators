- 파일 4개, 출력 120.005 Hz, 참값 HS 289개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_SLOW_L.csv +33 / -66; S01_WALK_SLOW_R.csv +5 / -111; S02_WALK_SLOW_2_L.csv +11 / -1; S02_WALK_SLOW_2_R.csv +11 / +4

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +5.8 | 25.4 | 4.0 | -0.4 ± 21.3 | 0.0 | 2.99 |  |
| Butterworth | causal | BW causal fc=10 | +24.8 | 23.2 | 7.2 | +19.7 ± 19.8 | 23.4 | 1.94 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +13.6 | 26.0 | 3.4 | +8.3 ± 24.6 | 8.3 | 2.80 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +21.2 | 23.8 | 6.5 | +14.9 ± 21.2 | 16.7 | 2.01 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.2 | 23.3 | 3.4 | +22.3 ± 20.6 | 25.0 | 1.32 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.4 | 23.1 | 7.3 | +30.0 ± 20.0 | 33.3 | 0.95 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.1 | 24.1 | 11.2 | +45.4 ± 18.7 | 50.0 | 1.41 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.0 | 24.0 | 9.3 | +61.6 ± 18.0 | 66.7 | 1.77 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +82.9 | 23.8 | 9.5 | +78.5 ± 17.8 | 83.3 | 1.69 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +98.8 | 23.6 | 10.6 | +95.9 ± 17.8 | 100.0 | 1.50 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 24.5 | 0.0 | -2.9 ± 19.7 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.9 | 24.5 | 6.2 | +10.8 ± 19.1 | 7.2 | 2.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +13.1 | 24.5 | 5.4 | +8.9 ± 19.8 | 9.0 | 2.11 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +20.5 | 24.0 | 5.6 | +14.7 ± 19.3 | 16.7 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.9 | 24.2 | 5.0 | +21.1 ± 19.2 | 24.9 | 1.60 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +38.5 | 24.6 | 5.4 | +28.8 ± 19.2 | 33.2 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +55.0 | 24.8 | 5.2 | +45.4 ± 19.6 | 50.0 | 1.65 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +71.6 | 24.6 | 4.6 | +62.9 ± 19.8 | 66.7 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +88.3 | 24.7 | 5.1 | +79.9 ± 19.9 | 83.3 | 1.64 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.5 | 23.4 | 5.0 | +96.8 ± 20.0 | 100.0 | 1.64 |  |
| 1euro | offline | 1€ fwd-bwd | +5.0 | 24.8 | 5.0 | -3.2 ± 19.9 | 0.0 | 1.63 |  |
| Kalman | causal | KF | +8.8 | 24.1 | 9.3 | +0.1 ± 22.5 | 0.0 | 3.82 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +12.9 | 23.6 | 7.4 | +7.0 ± 20.9 | 8.6 | 1.61 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.2 | 23.3 | 2.7 | +14.1 ± 20.0 | 16.9 | 0.76 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.5 | 23.2 | 5.1 | +22.3 ± 19.8 | 25.2 | 0.74 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.6 | 27.7 | 2.2 | +30.6 ± 19.9 | 33.5 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.7 | 23.2 | 4.7 | +47.3 ± 19.7 | 50.0 | 0.28 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 24.3 | 7.5 | +63.8 ± 19.6 | 66.7 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 24.4 | 0.5 | +80.5 ± 19.6 | 83.3 | 0.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +99.8 | 23.1 | 0.8 | +97.2 ± 19.7 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | +0.4 | 24.3 | 4.3 | -2.8 ± 19.7 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.2 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 1129.8, p = 2.6e-243 (보폭 287개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 8.1e-49, Holm 보정 p = 3.3e-48
- 1€ causal vs 사후: Wilcoxon p = 8.1e-49, Holm 보정 p = 2.4e-48
- KF vs 사후: Wilcoxon p = 8.1e-49, Holm 보정 p = 1.6e-48
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 8.1e-49, Holm 보정 p = 8.1e-49
