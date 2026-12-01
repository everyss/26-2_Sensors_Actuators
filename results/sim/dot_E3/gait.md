- 파일 2개, 출력 60 Hz, 참값 HS 78개, fc = 10.0 Hz, 칼만 q = 625771 (R = 1.0), 고정지연 d = 1(17 ms), 2(33 ms), 3(50 ms), 4(67 ms), 5(83 ms), 6(100 ms)
- 참값: Arduino 명령 펄스(서보 지연 포함 → 실효 지연은 사후 대비 차이로 봄)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): dot_E3_r1.csv +249 / +25; dot_E3_r2.csv +248 / +25

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | -10.9 | 2.3 | +6.8 ± 1.8 | 0.0 | 3.99 |  |
| Butterworth | causal | BW causal fc=10 | +23.0 | 1.2 | +19.2 ± 1.0 | 20.3 | 4.19 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +6.6 | 2.3 | +21.6 ± 1.6 | 16.7 | 3.24 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +29.4 | 0.6 | +31.1 ± 1.1 | 33.3 | 1.44 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +50.0 | 1.1 | +43.9 ± 0.9 | 50.0 | 1.99 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +69.3 | 1.2 | +59.3 ± 0.9 | 66.7 | 2.35 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=5 | +87.4 | 1.1 | +76.4 ± 0.8 | 83.3 | 2.26 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +105.0 | 1.0 | +94.1 ± 0.7 | 100.0 | 2.00 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 0.9 | +0.2 ± 0.8 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | -2.5 | 1.8 | +11.1 ± 1.4 | 0.0 | 5.79 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +7.7 | 2.6 | +15.9 ± 0.9 | 16.9 | 2.89 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +24.6 | 2.7 | +24.4 ± 0.5 | 33.4 | 2.92 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +41.4 | 2.7 | +42.6 ± 1.4 | 50.0 | 2.95 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +58.1 | 2.8 | +63.4 ± 1.0 | 66.7 | 2.94 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=5 | +74.8 | 2.8 | +80.4 ± 1.0 | 83.4 | 2.93 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +91.5 | 2.8 | +97.1 ± 1.0 | 100.1 | 2.93 |  |
| 1euro | offline | 1€ fwd-bwd | -8.5 | 2.8 | -3.0 ± 1.0 | 0.0 | 2.92 |  |
| Kalman | causal | KF | -5.9 | 1.3 | +7.8 ± 1.7 | 0.0 | 3.76 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +16.0 | 0.8 | +15.9 ± 1.1 | 17.0 | 1.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=2 | +32.3 | 0.8 | +33.6 ± 1.1 | 33.6 | 1.01 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +48.0 | 5.0 | +50.0 ± 0.8 | 50.1 | 0.50 |  |
| Kalman | fixed-lag | KF fixed-lag d=4 | +65.5 | 0.8 | +65.9 ± 0.8 | 66.7 | 0.48 | O |
| Kalman | fixed-lag | KF fixed-lag d=5 | +82.2 | 0.8 | +82.5 ± 0.9 | 83.3 | 0.49 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +98.8 | 0.8 | +99.2 ± 0.8 | 100.0 | 0.48 | O |
| Kalman | offline | RTS | -1.2 | 0.8 | -0.8 ± 0.8 | 0.0 | 0.48 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **16.0 ms** (KF fixed-lag d=1)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 302.3, p = 3.4e-64 (보폭 78개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.7e-14, Holm 보정 p = 6.7e-14
- KF vs 사후: Wilcoxon p = 1.7e-14, Holm 보정 p = 5e-14
- KF fixed-lag d=1 vs 사후: Wilcoxon p = 1.7e-14, Holm 보정 p = 3.4e-14
- 1€ causal vs 사후: Wilcoxon p = 1.4e-10, Holm 보정 p = 1.4e-10
