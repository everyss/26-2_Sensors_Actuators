- 파일 1개, 출력 120.005 Hz, 참값 HS 109개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_FAST_R.csv +41 / -36

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.8 | 3.2 | 1.6 | -0.4 ± 5.0 | 0.0 | 5.56 |  |
| Butterworth | causal | BW causal fc=10 | +24.3 | 3.4 | 0.6 | +24.1 ± 7.9 | 23.4 | 3.55 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.9 | 3.3 | 1.5 | +7.9 ± 5.0 | 8.3 | 5.16 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +20.3 | 3.4 | 1.1 | +17.0 ± 5.3 | 16.7 | 3.62 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.6 | 3.5 | 0.9 | +25.5 ± 5.6 | 25.0 | 2.35 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.4 | 3.4 | 0.5 | +34.6 ± 6.0 | 33.3 | 1.79 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.5 | 3.4 | 0.1 | +51.7 ± 7.0 | 50.0 | 2.79 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.4 | 3.4 | 0.5 | +68.3 ± 7.6 | 66.7 | 3.44 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +85.0 | 3.4 | 0.7 | +84.3 ± 6.8 | 83.3 | 3.20 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.1 | 3.4 | 0.9 | +100.5 ± 7.4 | 100.0 | 2.71 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 3.4 | 0.0 | +0.0 ± 6.4 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +7.8 | 3.5 | 1.5 | +9.6 ± 7.0 | 5.2 | 6.81 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +11.7 | 3.5 | 1.3 | +8.5 ± 5.3 | 8.5 | 3.83 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +20.5 | 3.3 | 1.5 | +18.2 ± 6.8 | 16.5 | 3.40 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +29.3 | 3.4 | 1.5 | +26.4 ± 5.4 | 24.8 | 3.43 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +37.5 | 3.4 | 1.4 | +33.6 ± 5.2 | 33.2 | 3.47 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +54.0 | 3.3 | 1.3 | +50.5 ± 5.9 | 50.0 | 3.42 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.7 | 3.4 | 1.4 | +67.3 ± 5.7 | 66.6 | 3.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.4 | 3.4 | 1.4 | +83.9 ± 5.7 | 83.3 | 3.41 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +104.1 | 3.4 | 1.4 | +100.6 ± 5.9 | 100.0 | 3.40 |  |
| 1euro | offline | 1€ fwd-bwd | +4.1 | 3.4 | 1.4 | +0.7 ± 5.8 | 0.0 | 3.39 |  |
| Kalman | causal | KF | +7.3 | 3.5 | 1.2 | +2.6 ± 4.9 | 0.0 | 6.90 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.4 | 3.5 | 1.0 | +8.8 ± 6.6 | 8.6 | 2.88 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.3 | 3.6 | 0.6 | +18.2 ± 8.3 | 16.9 | 1.39 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.0 | 3.6 | 0.4 | +26.9 ± 7.9 | 25.2 | 1.38 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.6 | 3.6 | 0.5 | +35.5 ± 7.8 | 33.5 | 1.23 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.8 | 3.4 | 0.2 | +51.4 ± 6.1 | 50.1 | 0.49 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +67.0 | 3.4 | 0.0 | +67.0 ± 6.5 | 66.7 | 0.16 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.7 | 3.4 | 0.1 | +83.7 ± 6.3 | 83.3 | 0.19 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.4 | 3.4 | 0.1 | +100.3 ± 6.4 | 100.0 | 0.18 | O |
| Kalman | offline | RTS | +0.4 | 3.4 | 0.1 | +0.3 ± 6.6 | 0.0 | 0.18 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.3 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 427.5, p = 3.2e-91 (보폭 109개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 5.1e-19
- 1€ causal vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 3.8e-19
- KF vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 2.6e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 1.3e-19
