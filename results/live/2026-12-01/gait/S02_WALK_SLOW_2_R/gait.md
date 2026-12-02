- 파일 1개, 출력 120.005 Hz, 참값 HS 73개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_SLOW_2_R.csv +52 / +4

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +7.5 | 14.8 | 2.8 | +11.4 ± 36.0 | 0.0 | 3.33 |  |
| Butterworth | causal | BW causal fc=10 | +25.1 | 12.8 | 1.1 | +19.3 ± 30.7 | 23.4 | 1.99 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +15.4 | 14.7 | 2.6 | +19.3 ± 36.3 | 8.3 | 3.12 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +21.9 | 14.0 | 2.1 | +22.0 ± 38.1 | 16.7 | 2.25 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.6 | 13.0 | 1.3 | +16.4 ± 35.9 | 25.0 | 1.49 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.5 | 12.3 | 0.8 | +24.8 ± 35.4 | 33.3 | 1.07 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +50.4 | 11.3 | 0.1 | +44.8 ± 29.0 | 50.0 | 1.51 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +65.6 | 10.3 | 0.8 | +61.3 ± 25.8 | 66.7 | 1.87 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +81.4 | 10.2 | 1.4 | +79.0 ± 23.5 | 83.3 | 1.77 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +97.2 | 9.8 | 1.7 | +96.6 ± 21.7 | 100.0 | 1.53 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 11.0 | 0.0 | +0.0 ± 30.6 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +11.8 | 15.7 | 3.3 | +19.9 ± 29.3 | 7.0 | 3.06 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +13.8 | 14.5 | 2.5 | +18.8 ± 32.6 | 8.9 | 2.32 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +20.6 | 13.1 | 1.0 | +22.4 ± 31.7 | 16.7 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +30.8 | 14.4 | 2.3 | +20.8 ± 32.2 | 24.9 | 1.80 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +39.3 | 14.5 | 2.1 | +26.0 ± 32.4 | 33.2 | 1.84 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +55.6 | 14.3 | 1.8 | +36.1 ± 27.8 | 50.0 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +72.3 | 14.1 | 1.7 | +55.8 ± 32.7 | 66.7 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +89.0 | 14.2 | 1.8 | +72.7 ± 33.1 | 83.3 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +105.6 | 14.2 | 1.8 | +89.5 ± 33.6 | 100.0 | 1.85 |  |
| 1euro | offline | 1€ fwd-bwd | +5.6 | 14.2 | 1.8 | -10.5 ± 33.5 | 0.0 | 1.84 |  |
| Kalman | causal | KF | +9.2 | 14.5 | 2.4 | -3.6 ± 38.8 | 0.0 | 4.03 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +13.7 | 14.0 | 2.4 | +10.1 ± 33.4 | 8.6 | 1.72 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.6 | 12.8 | 1.3 | +16.6 ± 32.7 | 16.9 | 0.81 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.5 | 12.2 | 0.9 | +22.8 ± 30.6 | 25.2 | 0.78 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.5 | 12.5 | 1.2 | +31.4 ± 31.2 | 33.5 | 0.71 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.6 | 11.7 | 0.4 | +51.3 ± 29.9 | 50.0 | 0.30 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.3 | 10.7 | 0.1 | +67.0 ± 30.5 | 66.7 | 0.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.1 | 11.3 | 0.1 | +83.6 ± 30.6 | 83.3 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +99.7 | 11.3 | 0.1 | +100.2 ± 30.6 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | -0.2 | 11.4 | 0.1 | +0.1 ± 30.9 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.6 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 283.2, p = 4.5e-60 (보폭 71개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 9.7e-13
- 1€ causal vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 7.3e-13
- KF vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 4.9e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 2.4e-13
