- 파일 1개, 출력 120.005 Hz, 참값 HS 72개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_SLOW_2_L.csv +44 / -1

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +7.1 | 8.2 | 1.9 | +8.8 ± 7.7 | 0.0 | 3.77 |  |
| Butterworth | causal | BW causal fc=10 | +25.1 | 6.6 | 0.9 | +24.4 ± 8.4 | 23.4 | 2.28 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +15.0 | 7.9 | 1.9 | +16.7 ± 7.7 | 8.3 | 3.52 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +21.8 | 7.7 | 1.5 | +23.5 ± 8.5 | 16.7 | 2.53 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.6 | 7.1 | 1.1 | +29.4 ± 8.1 | 25.0 | 1.67 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.8 | 6.6 | 0.7 | +35.5 ± 8.9 | 33.3 | 1.19 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.2 | 6.1 | 0.1 | +49.4 ± 8.9 | 50.0 | 1.73 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.0 | 5.8 | 0.6 | +64.2 ± 8.4 | 66.7 | 2.17 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.3 | 5.8 | 1.0 | +80.2 ± 8.2 | 83.3 | 2.08 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.2 | 5.6 | 1.3 | +96.7 ± 8.2 | 100.0 | 1.84 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 6.0 | 0.0 | +0.0 ± 7.8 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.6 | 8.4 | 2.6 | +17.3 ± 6.9 | 6.4 | 3.82 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +13.2 | 7.8 | 1.7 | +16.1 ± 7.3 | 8.8 | 2.63 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +21.6 | 7.5 | 1.1 | +20.8 ± 7.5 | 16.6 | 2.19 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +30.9 | 7.9 | 1.6 | +26.5 ± 8.9 | 24.9 | 2.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +39.0 | 7.7 | 1.6 | +34.4 ± 10.4 | 33.2 | 2.18 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +55.5 | 7.6 | 1.5 | +52.6 ± 10.0 | 50.0 | 2.19 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +72.2 | 7.6 | 1.5 | +69.9 ± 8.9 | 66.7 | 2.18 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +88.9 | 7.6 | 1.5 | +86.5 ± 9.1 | 83.3 | 2.18 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +105.5 | 7.6 | 1.5 | +103.4 ± 9.4 | 100.0 | 2.17 |  |
| 1euro | offline | 1€ fwd-bwd | +5.6 | 7.6 | 1.5 | +3.5 ± 9.1 | 0.0 | 2.17 |  |
| Kalman | causal | KF | +9.2 | 7.7 | 1.7 | +6.9 ± 14.8 | 0.0 | 4.73 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +13.1 | 7.4 | 1.6 | +13.6 ± 8.9 | 8.6 | 2.00 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.2 | 6.6 | 1.1 | +19.3 ± 8.9 | 16.9 | 0.94 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.7 | 6.4 | 0.7 | +26.6 ± 8.6 | 25.2 | 0.91 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.4 | 6.5 | 0.8 | +35.5 ± 8.3 | 33.5 | 0.82 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.1 | 6.3 | 0.1 | +51.7 ± 7.1 | 50.1 | 0.35 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 6.0 | 0.1 | +67.0 ± 7.8 | 66.7 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 6.0 | 0.0 | +83.8 ± 7.9 | 83.3 | 0.11 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.4 | 6.0 | 0.0 | +100.3 ± 7.9 | 100.0 | 0.11 | O |
| Kalman | offline | RTS | +0.4 | 6.0 | 0.0 | +0.2 ± 8.0 | 0.0 | 0.11 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.2 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 288.0, p = 4.2e-61 (보폭 72개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 6.6e-13
- 1€ causal vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 5e-13
- KF vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 3.3e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 1.7e-13
