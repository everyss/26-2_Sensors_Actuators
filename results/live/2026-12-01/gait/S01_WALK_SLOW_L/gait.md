- 파일 1개, 출력 120.005 Hz, 참값 HS 72개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_SLOW_L.csv +33 / -66

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +5.1 | 44.0 | 2.5 | -7.1 ± 24.7 | 0.0 | 2.67 |  |
| Butterworth | causal | BW causal fc=10 | +25.0 | 43.6 | 1.3 | +11.9 ± 23.8 | 23.3 | 1.83 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +13.2 | 44.0 | 2.5 | +0.4 ± 25.2 | 8.3 | 2.49 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +20.6 | 43.9 | 2.1 | +8.0 ± 24.8 | 16.7 | 1.79 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.0 | 43.7 | 1.7 | +15.3 ± 24.3 | 25.0 | 1.17 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.5 | 43.6 | 1.3 | +22.9 ± 23.5 | 33.3 | 0.84 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.2 | 43.3 | 33.6 | +37.2 ± 22.2 | 50.0 | 1.26 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.3 | 43.1 | 23.8 | +52.8 ± 21.5 | 66.7 | 1.59 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.4 | 42.9 | 22.4 | +69.8 ± 21.3 | 83.3 | 1.53 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.3 | 42.8 | 25.7 | +87.7 ± 21.2 | 100.0 | 1.37 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 43.3 | 0.0 | -9.9 ± 24.0 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +9.8 | 44.1 | 2.4 | +2.8 ± 21.7 | 7.5 | 2.25 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +12.0 | 43.9 | 2.3 | +1.3 ± 22.3 | 9.1 | 1.89 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.7 | 43.8 | 2.0 | +6.8 ± 22.0 | 16.7 | 1.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.0 | 43.9 | 2.3 | +13.1 ± 22.3 | 24.9 | 1.37 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.5 | 43.9 | 2.3 | +21.3 ± 22.3 | 33.2 | 1.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.9 | 43.8 | 2.4 | +38.7 ± 22.6 | 49.9 | 1.42 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.5 | 43.8 | 2.1 | +56.1 ± 23.0 | 66.6 | 1.40 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.2 | 43.8 | 2.2 | +73.0 ± 23.1 | 83.3 | 1.40 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.9 | 43.8 | 2.2 | +89.6 ± 22.9 | 100.0 | 1.40 |  |
| 1euro | offline | 1€ fwd-bwd | +3.9 | 43.8 | 2.2 | -10.3 ± 22.9 | 0.0 | 1.39 |  |
| Kalman | causal | KF | +7.8 | 43.9 | 2.1 | -5.2 ± 27.2 | 0.0 | 3.45 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +12.4 | 43.9 | 16.6 | -0.2 ± 25.1 | 8.6 | 1.45 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.3 | 43.7 | 1.4 | +6.5 ± 24.0 | 16.9 | 0.68 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.7 | 43.6 | 1.2 | +14.6 ± 23.9 | 25.2 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.5 | 43.6 | 1.2 | +23.0 ± 24.0 | 33.5 | 0.60 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.1 | 43.4 | 0.5 | +39.9 ± 24.1 | 50.0 | 0.25 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.8 | 43.3 | 16.2 | +56.7 ± 23.9 | 66.7 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 43.3 | 0.1 | +73.4 ± 23.8 | 83.3 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 43.3 | 0.2 | +90.1 ± 23.9 | 100.0 | 0.08 | O |
| Kalman | offline | RTS | +0.3 | 43.3 | 13.3 | -9.9 ± 23.8 | 0.0 | 0.08 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.3 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 288.0, p = 4.2e-61 (보폭 72개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 6.6e-13
- 1€ causal vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 5e-13
- KF vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 3.3e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 1.7e-13
