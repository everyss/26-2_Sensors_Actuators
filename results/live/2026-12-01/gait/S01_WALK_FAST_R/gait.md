- 파일 1개, 출력 120.005 Hz, 참값 HS 108개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_FAST_R.csv +22 / -37

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +6.2 | 18.0 | 2.1 | -13.8 ± 26.5 | 0.0 | 5.02 |  |
| Butterworth | causal | BW causal fc=10 | +25.1 | 18.0 | 0.9 | +8.4 ± 26.4 | 23.4 | 3.20 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +14.2 | 18.0 | 1.9 | -5.5 ± 26.4 | 8.3 | 4.66 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +21.2 | 18.0 | 1.3 | +2.3 ± 26.4 | 16.7 | 3.27 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +28.3 | 17.9 | 1.0 | +10.2 ± 26.3 | 25.0 | 2.13 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.8 | 17.8 | 0.7 | +18.2 ± 26.4 | 33.3 | 1.59 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.5 | 17.5 | 0.1 | +34.6 ± 26.4 | 50.0 | 2.48 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.8 | 17.3 | 0.6 | +51.4 ± 26.4 | 66.7 | 3.09 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +83.8 | 17.1 | 1.0 | +68.5 ± 26.5 | 83.3 | 2.93 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.7 | 17.0 | 1.3 | +85.8 ± 26.5 | 100.0 | 2.55 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 17.5 | 0.0 | -15.1 ± 26.5 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.1 | 18.3 | 1.9 | -5.0 ± 26.8 | 5.8 | 5.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +12.8 | 18.0 | 1.6 | -5.3 ± 26.5 | 8.6 | 3.43 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +20.5 | 17.6 | 1.4 | +1.2 ± 26.3 | 16.5 | 2.97 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +30.1 | 18.0 | 1.6 | +9.6 ± 26.2 | 24.8 | 2.99 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +38.3 | 17.9 | 1.6 | +18.5 ± 26.3 | 33.2 | 3.03 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +54.6 | 17.8 | 1.5 | +35.6 ± 26.3 | 50.0 | 3.01 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +71.3 | 17.8 | 1.5 | +52.4 ± 26.4 | 66.7 | 2.99 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +88.0 | 17.8 | 1.5 | +69.3 ± 26.4 | 83.3 | 2.97 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.7 | 17.8 | 1.5 | +85.9 ± 26.4 | 100.0 | 2.97 |  |
| 1euro | offline | 1€ fwd-bwd | +4.7 | 17.8 | 1.5 | -14.1 ± 26.4 | 0.0 | 2.97 |  |
| Kalman | causal | KF | +8.3 | 18.0 | 1.6 | -11.7 ± 26.2 | 0.0 | 6.42 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +13.1 | 18.2 | 1.5 | -5.3 ± 26.4 | 8.6 | 2.67 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +19.4 | 18.1 | 1.1 | +2.3 ± 26.4 | 16.9 | 1.27 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.7 | 17.9 | 0.7 | +10.8 ± 26.4 | 25.2 | 1.26 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.4 | 18.0 | 0.9 | +18.8 ± 26.4 | 33.5 | 1.13 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.9 | 17.5 | 0.2 | +34.4 ± 26.5 | 50.1 | 0.46 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 17.5 | 0.1 | +51.5 ± 26.5 | 66.7 | 0.14 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 17.5 | 0.1 | +68.3 ± 26.5 | 83.3 | 0.15 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 17.5 | 0.1 | +85.0 ± 26.5 | 100.0 | 0.14 | O |
| Kalman | offline | RTS | +0.3 | 17.5 | 0.1 | -14.9 ± 26.5 | 0.0 | 0.14 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **19.4 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 431.2, p = 5e-92 (보폭 108개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.9e-19, Holm 보정 p = 7.5e-19
- 1€ causal vs 사후: Wilcoxon p = 1.9e-19, Holm 보정 p = 5.6e-19
- KF vs 사후: Wilcoxon p = 1.9e-19, Holm 보정 p = 3.7e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.9e-19, Holm 보정 p = 1.9e-19
