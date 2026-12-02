- 파일 1개, 출력 120.005 Hz, 참값 HS 72개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_SLOW_R.csv +5 / -111

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.7 | 26.3 | 6.0 | -0.1 ± 16.5 | 0.0 | 2.20 |  |
| Butterworth | causal | BW causal fc=10 | +23.2 | 24.9 | 11.4 | +23.2 ± 16.6 | 23.3 | 1.66 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.7 | 26.2 | 5.6 | +10.8 ± 29.3 | 8.3 | 2.06 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +18.9 | 25.7 | 14.0 | +15.7 ± 17.3 | 16.7 | 1.48 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.2 | 25.3 | 4.9 | +24.4 ± 16.8 | 25.0 | 0.96 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +33.6 | 25.0 | 11.7 | +33.0 ± 16.5 | 33.3 | 0.70 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +50.8 | 27.8 | 9.8 | +49.9 ± 16.2 | 50.0 | 1.14 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +66.9 | 27.4 | 10.7 | +66.5 ± 16.1 | 66.7 | 1.45 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +82.8 | 27.2 | 11.6 | +83.2 ± 16.1 | 83.3 | 1.41 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +98.7 | 27.0 | 12.1 | +99.8 ± 16.1 | 100.0 | 1.27 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 30.0 | 0.0 | -0.3 ± 16.4 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +10.1 | 28.0 | 12.8 | +12.2 ± 16.1 | 7.9 | 1.80 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +11.9 | 28.9 | 7.2 | +10.0 ± 16.4 | 9.2 | 1.60 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +18.7 | 27.9 | 12.9 | +16.7 ± 16.1 | 16.8 | 1.12 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +27.9 | 28.3 | 10.0 | +24.3 ± 16.0 | 24.9 | 1.09 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.9 | 29.5 | 11.0 | +32.5 ± 16.2 | 33.2 | 1.13 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.7 | 30.6 | 9.4 | +49.2 ± 16.5 | 49.9 | 1.16 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.2 | 29.9 | 7.9 | +66.2 ± 16.3 | 66.6 | 1.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.9 | 30.1 | 9.4 | +82.9 ± 16.3 | 83.3 | 1.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +101.6 | 24.9 | 8.9 | +99.6 ± 16.3 | 100.0 | 1.15 |  |
| 1euro | offline | 1€ fwd-bwd | +3.7 | 30.3 | 8.8 | -0.3 ± 16.3 | 0.0 | 1.14 |  |
| Kalman | causal | KF | +6.5 | 26.4 | 6.3 | +1.6 ± 17.5 | 0.0 | 3.08 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.9 | 25.7 | 5.8 | +8.8 ± 17.0 | 8.6 | 1.27 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +17.6 | 25.3 | 5.0 | +17.2 ± 16.6 | 16.9 | 0.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +25.9 | 25.1 | 16.2 | +25.6 ± 16.6 | 25.2 | 0.60 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +33.7 | 25.1 | 4.8 | +33.9 ± 16.6 | 33.5 | 0.54 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +48.2 | 24.8 | 13.1 | +49.9 ± 16.4 | 50.0 | 0.22 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.8 | 30.0 | 12.2 | +66.4 ± 16.4 | 66.7 | 0.06 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 30.1 | 0.4 | +83.0 ± 16.4 | 83.3 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +98.2 | 24.7 | 1.9 | +99.7 ± 16.4 | 100.0 | 0.06 | O |
| Kalman | offline | RTS | +0.3 | 30.0 | 2.3 | -0.3 ± 16.4 | 0.0 | 0.07 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **17.6 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 273.9, p = 4.6e-58 (보폭 71개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 9.7e-13
- 1€ causal vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 7.3e-13
- KF vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 4.9e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 2.4e-13
