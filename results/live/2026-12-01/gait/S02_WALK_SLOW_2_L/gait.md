- 파일 1개, 출력 120.005 Hz, 참값 HS 72개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_SLOW_2_L.csv +11 / -1

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +7.0 | 18.0 | 1.9 | +5.1 ± 16.5 | 0.0 | 3.77 |  |
| Butterworth | causal | BW causal fc=10 | +25.2 | 17.4 | 0.8 | +23.8 ± 13.9 | 23.4 | 2.28 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +14.9 | 17.9 | 1.8 | +13.3 ± 16.4 | 8.3 | 3.52 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +21.7 | 17.7 | 1.5 | +20.5 ± 15.9 | 16.7 | 2.53 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.6 | 17.5 | 1.1 | +27.4 ± 15.2 | 25.0 | 1.67 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.8 | 17.3 | 0.7 | +34.4 ± 14.5 | 33.3 | 1.19 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.2 | 17.0 | 0.1 | +49.3 ± 13.3 | 50.0 | 1.73 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.1 | 16.8 | 0.6 | +65.3 ± 12.8 | 66.7 | 2.17 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.1 | 16.6 | 1.0 | +82.0 ± 12.9 | 83.3 | 2.08 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.0 | 16.5 | 1.3 | +99.0 ± 13.3 | 100.0 | 1.84 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 17.0 | 0.0 | +0.6 ± 14.5 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.7 | 18.2 | 2.3 | +16.0 ± 14.4 | 6.4 | 3.82 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +13.4 | 17.8 | 1.7 | +14.4 ± 15.2 | 8.8 | 2.63 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +21.4 | 17.3 | 1.1 | +19.7 ± 14.4 | 16.6 | 2.19 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +30.8 | 17.5 | 1.6 | +25.9 ± 13.9 | 24.9 | 2.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +39.0 | 17.7 | 1.6 | +32.9 ± 14.4 | 33.2 | 2.18 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +55.4 | 17.5 | 1.4 | +50.1 ± 14.5 | 50.0 | 2.19 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +72.1 | 17.5 | 1.4 | +68.1 ± 15.0 | 66.7 | 2.18 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +88.8 | 17.5 | 1.4 | +84.9 ± 15.1 | 83.3 | 2.18 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +105.5 | 17.5 | 1.4 | +101.8 ± 15.1 | 100.0 | 2.17 |  |
| 1euro | offline | 1€ fwd-bwd | +5.5 | 17.5 | 1.4 | +1.9 ± 15.0 | 0.0 | 2.17 |  |
| Kalman | causal | KF | +9.2 | 17.8 | 1.7 | +2.8 ± 17.7 | 0.0 | 4.73 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +13.3 | 17.8 | 1.6 | +11.6 ± 15.3 | 8.6 | 2.00 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.5 | 17.5 | 1.1 | +18.3 ± 14.3 | 16.9 | 0.94 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.8 | 17.3 | 0.7 | +26.2 ± 14.1 | 25.2 | 0.91 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.5 | 17.4 | 0.8 | +34.8 ± 14.2 | 33.5 | 0.82 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.1 | 17.1 | 0.3 | +51.5 ± 14.1 | 50.1 | 0.35 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 17.0 | 0.1 | +67.4 ± 14.1 | 66.7 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 17.0 | 0.1 | +84.2 ± 14.4 | 83.3 | 0.11 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 17.0 | 0.1 | +100.8 ± 14.5 | 100.0 | 0.11 | O |
| Kalman | offline | RTS | +0.4 | 17.0 | 0.1 | +0.8 ± 14.6 | 0.0 | 0.11 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.5 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 288.0, p = 4.2e-61 (보폭 72개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 6.6e-13
- 1€ causal vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 5e-13
- KF vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 3.3e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 1.7e-13
