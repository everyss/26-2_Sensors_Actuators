- 파일 1개, 출력 120.005 Hz, 참값 HS 39개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: Arduino 명령 펄스(서보 지연 포함 → 실효 지연은 사후 대비 차이로 봄)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): dot_app_r1_std.csv +195 / -23

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | -14.2 | 1.4 | +11.1 ± 0.8 | 0.0 | 5.26 |  |
| Butterworth | causal | BW causal fc=10 | +23.9 | 0.7 | +23.7 ± 0.5 | 23.7 | 1.83 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | -5.0 | 1.3 | +18.6 ± 0.8 | 8.3 | 4.63 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +7.0 | 1.0 | +23.2 ± 0.5 | 16.7 | 2.78 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +18.2 | 0.8 | +28.1 ± 0.5 | 25.0 | 1.73 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +29.4 | 0.7 | +33.2 ± 0.5 | 33.3 | 1.21 | O |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +50.6 | 0.6 | +44.9 ± 0.5 | 50.0 | 1.81 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +70.3 | 0.6 | +59.7 ± 0.5 | 66.7 | 2.28 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +88.8 | 0.6 | +76.6 ± 0.5 | 83.3 | 2.20 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +106.6 | 0.6 | +94.2 ± 0.5 | 100.0 | 1.94 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 0.6 | +0.0 ± 0.5 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | -3.9 | 1.2 | +15.3 ± 0.5 | 5.8 | 5.03 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | -3.0 | 1.2 | +15.0 ± 0.5 | 8.9 | 3.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +5.7 | 1.2 | +17.2 ± 0.5 | 16.8 | 3.70 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +14.2 | 1.3 | +19.8 ± 0.5 | 25.0 | 3.70 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +22.6 | 1.3 | +23.8 ± 0.6 | 33.4 | 3.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +39.3 | 1.3 | +50.6 ± 0.6 | 50.1 | 3.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +55.9 | 1.7 | +68.0 ± 0.5 | 66.7 | 3.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +72.7 | 1.3 | +84.6 ± 0.5 | 83.4 | 3.72 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +89.4 | 1.3 | +101.2 ± 0.5 | 100.1 | 3.72 |  |
| 1euro | offline | 1€ fwd-bwd | -10.6 | 1.3 | +1.2 ± 0.5 | 0.0 | 3.71 |  |
| Kalman | causal | KF | -4.2 | 0.7 | +12.8 ± 0.6 | 0.0 | 5.17 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +5.0 | 0.7 | +14.9 ± 0.5 | 8.8 | 2.22 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +16.1 | 0.7 | +18.8 ± 0.5 | 17.0 | 1.02 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +25.0 | 0.7 | +25.7 ± 0.5 | 25.4 | 0.97 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +33.1 | 0.7 | +34.7 ± 0.5 | 33.6 | 0.88 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.5 | 0.7 | +50.8 ± 0.5 | 50.1 | 0.38 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.2 | 0.7 | +66.6 ± 0.5 | 66.7 | 0.14 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +80.7 | 13.5 | +83.1 ± 0.5 | 83.3 | 0.14 |  |
| Kalman | fixed-lag | KF fixed-lag d=12 | +97.9 | 10.2 | +99.8 ± 0.5 | 100.0 | 0.13 |  |
| Kalman | offline | RTS | -0.4 | 0.7 | -0.2 ± 0.5 | 0.0 | 0.13 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: **29.4 ms** (FIR fixed-lag d=4)
- 1euro: 조건 만족 설정 없음
- Kalman: **16.1 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 190.8, p = 2.7e-39 (보폭 39개, 조건 6개)
- BW causal fc=10 vs 사후: Wilcoxon p = 3.6e-12, Holm 보정 p = 1.8e-11
- 1€ causal vs 사후: Wilcoxon p = 3.6e-12, Holm 보정 p = 1.5e-11
- KF vs 사후: Wilcoxon p = 3.6e-12, Holm 보정 p = 1.1e-11
- FIR fixed-lag d=4 vs 사후: Wilcoxon p = 3.6e-12, Holm 보정 p = 7.3e-12
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 3.6e-12, Holm 보정 p = 3.6e-12
