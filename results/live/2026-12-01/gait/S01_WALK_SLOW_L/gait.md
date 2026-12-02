- 파일 1개, 출력 120.005 Hz, 참값 HS 72개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_SLOW_L.csv +60 / -66

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.7 | 10.2 | 1.7 | +2.2 ± 10.2 | 0.0 | 2.67 |  |
| Butterworth | causal | BW causal fc=10 | +24.7 | 9.6 | 0.8 | +21.6 ± 11.3 | 23.3 | 1.83 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.8 | 10.1 | 1.7 | +10.5 ± 10.5 | 8.3 | 2.49 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.5 | 9.8 | 1.5 | +18.4 ± 9.8 | 16.7 | 1.79 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.3 | 9.6 | 1.2 | +25.6 ± 10.6 | 25.0 | 1.17 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.2 | 9.5 | 0.8 | +32.5 ± 10.8 | 33.3 | 0.84 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.1 | 9.9 | 0.1 | +45.9 ± 12.1 | 50.0 | 1.26 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.6 | 9.5 | 0.8 | +60.8 ± 11.6 | 66.7 | 1.59 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.4 | 9.3 | 1.3 | +78.2 ± 11.7 | 83.3 | 1.53 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +100.4 | 9.4 | 1.5 | +95.7 ± 11.5 | 100.0 | 1.37 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 10.1 | 0.0 | +0.0 ± 10.7 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +8.9 | 10.0 | 2.2 | +10.7 ± 8.9 | 7.5 | 2.25 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.9 | 10.0 | 1.7 | +9.5 ± 9.7 | 9.1 | 1.89 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +18.6 | 10.1 | 1.1 | +15.2 ± 10.0 | 16.7 | 1.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +27.8 | 10.0 | 1.4 | +22.0 ± 11.6 | 24.9 | 1.37 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.3 | 10.0 | 1.6 | +30.5 ± 12.1 | 33.2 | 1.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.9 | 9.9 | 1.4 | +48.2 ± 11.8 | 49.9 | 1.42 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.6 | 9.9 | 1.3 | +65.9 ± 11.4 | 66.6 | 1.40 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.3 | 9.9 | 1.3 | +82.9 ± 11.2 | 83.3 | 1.40 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.0 | 9.9 | 1.3 | +99.2 ± 11.2 | 100.0 | 1.40 |  |
| 1euro | offline | 1€ fwd-bwd | +3.0 | 9.9 | 1.3 | -0.7 ± 11.3 | 0.0 | 1.39 |  |
| Kalman | causal | KF | +6.8 | 10.0 | 1.9 | +6.2 ± 11.4 | 0.0 | 3.45 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.5 | 9.5 | 1.6 | +10.3 ± 11.1 | 8.6 | 1.45 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.9 | 9.7 | 1.0 | +16.6 ± 11.6 | 16.9 | 0.68 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.4 | 9.7 | 0.7 | +24.5 ± 12.0 | 25.2 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.3 | 9.7 | 0.9 | +33.0 ± 11.9 | 33.5 | 0.60 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.1 | 10.2 | 0.3 | +49.8 ± 11.2 | 50.0 | 0.25 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +67.0 | 10.2 | 0.1 | +66.5 ± 10.9 | 66.7 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 10.2 | 0.1 | +83.1 ± 10.8 | 83.3 | 0.08 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.4 | 10.2 | 0.1 | +100.0 ± 10.7 | 100.0 | 0.08 | O |
| Kalman | offline | RTS | +0.4 | 10.2 | 0.1 | -0.1 ± 10.6 | 0.0 | 0.08 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.9 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 288.0, p = 4.2e-61 (보폭 72개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 6.6e-13
- 1€ causal vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 5e-13
- KF vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 3.3e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 1.7e-13
