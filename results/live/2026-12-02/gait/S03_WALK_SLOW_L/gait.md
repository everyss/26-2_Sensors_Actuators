- 파일 1개, 출력 120.005 Hz, 참값 HS 66개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_SLOW_L.csv +52 / +42

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.2 | 9.2 | 2.7 | +2.7 ± 14.6 | 0.0 | 2.06 |  |
| Butterworth | causal | BW causal fc=10 | +24.5 | 8.5 | 0.9 | +23.1 ± 14.6 | 23.3 | 1.83 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.4 | 9.1 | 2.6 | +10.9 ± 15.0 | 8.3 | 1.91 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.2 | 8.9 | 1.8 | +18.6 ± 14.6 | 16.7 | 1.35 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.2 | 8.0 | 1.2 | +26.1 ± 14.3 | 25.0 | 0.90 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.1 | 8.3 | 0.7 | +33.4 ± 14.3 | 33.3 | 0.76 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.0 | 7.7 | 0.2 | +48.0 ± 14.7 | 50.0 | 1.24 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.9 | 8.0 | 0.9 | +63.6 ± 14.3 | 66.7 | 1.51 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.1 | 7.7 | 1.3 | +80.3 ± 14.7 | 83.3 | 1.39 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +100.1 | 7.6 | 1.6 | +97.4 ± 15.0 | 100.0 | 1.14 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 7.7 | 0.0 | +0.0 ± 14.6 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +8.6 | 9.4 | 2.8 | +11.1 ± 14.8 | 7.7 | 1.81 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.3 | 9.0 | 1.9 | +10.3 ± 14.3 | 9.1 | 1.55 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +18.9 | 8.6 | 1.4 | +16.2 ± 14.5 | 16.7 | 1.12 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.7 | 8.5 | 1.8 | +24.1 ± 13.9 | 24.9 | 1.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.2 | 9.0 | 2.0 | +33.1 ± 13.8 | 33.2 | 1.23 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.7 | 8.5 | 1.7 | +50.6 ± 14.0 | 49.9 | 1.27 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +70.4 | 8.5 | 1.7 | +67.5 ± 14.2 | 66.6 | 1.26 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +87.1 | 8.5 | 1.7 | +84.2 ± 14.2 | 83.3 | 1.25 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.7 | 8.5 | 1.7 | +100.8 ± 14.2 | 100.0 | 1.25 |  |
| 1euro | offline | 1€ fwd-bwd | +3.8 | 8.5 | 1.7 | +0.8 ± 14.2 | 0.0 | 1.24 |  |
| Kalman | causal | KF | +7.0 | 9.2 | 2.2 | +6.1 ± 14.1 | 0.0 | 2.79 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.0 | 8.5 | 1.9 | +10.9 ± 14.2 | 8.6 | 1.13 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.6 | 8.4 | 1.0 | +17.5 ± 14.4 | 16.8 | 0.57 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.2 | 8.4 | 0.7 | +25.7 ± 14.5 | 25.2 | 0.58 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +35.1 | 8.5 | 0.7 | +33.9 ± 14.5 | 33.5 | 0.52 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.3 | 8.0 | 0.3 | +50.0 ± 14.3 | 50.0 | 0.21 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.8 | 7.7 | 0.0 | +66.7 ± 14.5 | 66.7 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 7.7 | 0.1 | +83.3 ± 14.4 | 83.3 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 7.7 | 0.1 | +100.1 ± 14.4 | 100.0 | 0.07 | O |
| Kalman | offline | RTS | +0.3 | 7.7 | 0.1 | -0.0 ± 14.5 | 0.0 | 0.07 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.6 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 252.3, p = 2.1e-53 (보폭 66개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 6.6e-12
- 1€ causal vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 4.9e-12
- KF vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 3.3e-12
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.6e-12, Holm 보정 p = 1.6e-12
