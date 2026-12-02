- 파일 1개, 출력 120.005 Hz, 참값 HS 82개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_NORM_L.csv +51 / +27

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.1 | 8.2 | 2.7 | -2.8 ± 24.5 | 0.0 | 2.84 |  |
| Butterworth | causal | BW causal fc=10 | +24.0 | 7.1 | 0.8 | +20.6 ± 14.3 | 23.2 | 2.45 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.2 | 8.2 | 2.7 | +6.5 ± 22.5 | 8.3 | 2.65 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.6 | 8.2 | 2.0 | +13.7 ± 19.2 | 16.7 | 1.87 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.3 | 7.6 | 1.4 | +22.1 ± 16.7 | 25.0 | 1.24 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.0 | 7.2 | 0.8 | +30.2 ± 14.0 | 33.3 | 1.01 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.2 | 6.8 | 0.2 | +45.3 ± 11.4 | 50.0 | 1.61 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.6 | 6.3 | 0.7 | +61.8 ± 10.4 | 66.7 | 1.96 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.7 | 6.2 | 1.1 | +78.9 ± 9.0 | 83.3 | 1.80 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.6 | 6.6 | 1.3 | +96.9 ± 8.2 | 100.0 | 1.49 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 6.8 | 0.0 | -0.0 ± 11.5 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +8.2 | 8.9 | 2.4 | +14.0 ± 13.7 | 7.1 | 2.89 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.9 | 8.3 | 2.2 | +13.5 ± 14.0 | 8.9 | 2.01 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.3 | 8.0 | 2.1 | +15.8 ± 14.6 | 16.6 | 1.55 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.3 | 8.1 | 2.4 | +19.9 ± 10.5 | 24.8 | 1.59 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.7 | 8.2 | 2.4 | +25.3 ± 9.7 | 33.2 | 1.65 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.3 | 8.3 | 2.3 | +40.8 ± 16.1 | 49.9 | 1.65 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.9 | 8.3 | 2.2 | +60.5 ± 17.9 | 66.6 | 1.63 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.6 | 8.3 | 2.3 | +77.9 ± 17.4 | 83.3 | 1.63 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.3 | 8.3 | 2.3 | +94.3 ± 17.1 | 100.0 | 1.62 |  |
| 1euro | offline | 1€ fwd-bwd | +3.3 | 8.3 | 2.3 | -5.7 ± 17.3 | 0.0 | 1.62 |  |
| Kalman | causal | KF | +6.9 | 8.3 | 2.1 | -4.3 ± 28.1 | 0.0 | 3.71 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.1 | 8.2 | 1.8 | +6.2 ± 18.8 | 8.5 | 1.53 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.1 | 7.1 | 0.9 | +15.5 ± 14.8 | 16.8 | 0.76 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.9 | 7.1 | 0.7 | +23.0 ± 13.7 | 25.2 | 0.76 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.7 | 7.2 | 0.7 | +32.6 ± 14.3 | 33.5 | 0.68 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.1 | 6.9 | 0.2 | +48.8 ± 11.7 | 50.0 | 0.28 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 6.7 | 0.0 | +66.1 ± 12.2 | 66.7 | 0.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 6.8 | 0.0 | +82.6 ± 12.1 | 83.3 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 6.8 | 0.0 | +99.9 ± 11.8 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | +0.3 | 6.8 | 0.0 | -0.5 ± 11.9 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.1 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 328.0, p = 9.8e-70 (보폭 82개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 1.5e-14
- 1€ causal vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 1.1e-14
- KF vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 7.3e-15
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 3.7e-15, Holm 보정 p = 3.7e-15
