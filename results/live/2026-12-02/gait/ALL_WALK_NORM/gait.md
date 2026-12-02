- 파일 2개, 출력 120.005 Hz, 참값 HS 164개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_NORM_L.csv +51 / +27; S03_WALK_NORM_R.csv +57 / +17

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.8 | 8.3 | 2.2 | -3.4 ± 33.2 | 0.0 | 2.88 |  |
| Butterworth | causal | BW causal fc=10 | +24.4 | 7.5 | 0.7 | +17.8 ± 21.2 | 23.2 | 2.37 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.9 | 8.5 | 2.1 | +5.3 ± 32.0 | 8.3 | 2.69 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +20.1 | 8.4 | 1.6 | +11.9 ± 26.9 | 16.7 | 1.91 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.5 | 7.9 | 1.2 | +20.0 ± 23.6 | 25.0 | 1.27 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.2 | 7.5 | 0.7 | +27.6 ± 21.8 | 33.3 | 1.00 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.3 | 7.1 | 0.1 | +43.3 ± 19.5 | 50.0 | 1.56 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.9 | 6.3 | 0.6 | +61.1 ± 19.3 | 66.7 | 1.91 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.0 | 6.1 | 1.0 | +78.8 ± 19.9 | 83.3 | 1.77 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +100.0 | 6.1 | 1.2 | +99.4 ± 20.5 | 100.0 | 1.49 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 7.1 | 0.0 | -0.0 ± 24.6 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +9.2 | 8.9 | 2.1 | +11.0 ± 21.9 | 7.1 | 2.81 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +11.5 | 8.3 | 1.8 | +10.1 ± 24.5 | 8.9 | 2.01 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.6 | 8.0 | 1.5 | +13.3 ± 22.5 | 16.6 | 1.55 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.8 | 8.3 | 1.8 | +18.8 ± 20.0 | 24.8 | 1.56 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.2 | 8.4 | 1.8 | +25.4 ± 17.3 | 33.2 | 1.62 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.7 | 8.4 | 1.8 | +41.6 ± 20.1 | 49.9 | 1.63 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.3 | 8.4 | 1.7 | +59.6 ± 22.3 | 66.6 | 1.61 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.0 | 8.4 | 1.8 | +76.8 ± 22.2 | 83.3 | 1.60 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.7 | 8.4 | 1.7 | +93.6 ± 22.0 | 100.0 | 1.60 |  |
| 1euro | offline | 1€ fwd-bwd | +3.7 | 8.4 | 1.7 | -6.4 ± 22.1 | 0.0 | 1.59 |  |
| Kalman | causal | KF | +7.5 | 8.2 | 1.7 | -4.3 ± 31.4 | 0.0 | 3.73 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.8 | 8.3 | 1.4 | +4.3 ± 26.9 | 8.6 | 1.54 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.5 | 7.6 | 0.8 | +12.5 ± 22.0 | 16.8 | 0.76 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.1 | 7.4 | 0.6 | +20.4 ± 21.7 | 25.2 | 0.75 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.9 | 7.5 | 0.6 | +29.2 ± 21.7 | 33.5 | 0.68 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.0 | 7.3 | 0.2 | +45.4 ± 22.5 | 50.0 | 0.28 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 7.0 | 0.0 | +66.1 ± 25.4 | 66.7 | 0.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 7.0 | 0.0 | +82.8 ± 25.2 | 83.3 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 7.0 | 0.0 | +99.8 ± 25.0 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | +0.3 | 7.0 | 0.0 | -0.3 ± 25.0 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.5 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 656.0, p = 1.2e-140 (보폭 164개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.2e-28, Holm 보정 p = 4.6e-28
- 1€ causal vs 사후: Wilcoxon p = 1.2e-28, Holm 보정 p = 3.5e-28
- KF vs 사후: Wilcoxon p = 1.2e-28, Holm 보정 p = 2.3e-28
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.2e-28, Holm 보정 p = 1.2e-28
