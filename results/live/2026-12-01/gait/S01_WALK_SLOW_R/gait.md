- 파일 1개, 출력 120.005 Hz, 참값 HS 72개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_SLOW_R.csv +68 / -111

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.4 | 8.8 | 1.7 | -1.7 ± 14.6 | 0.0 | 2.20 |  |
| Butterworth | causal | BW causal fc=10 | +24.6 | 8.1 | 0.7 | +23.4 ± 14.3 | 23.3 | 1.66 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.6 | 8.8 | 1.6 | +6.6 ± 14.6 | 8.3 | 2.06 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.9 | 8.2 | 1.3 | +15.1 ± 14.7 | 16.7 | 1.48 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.1 | 8.4 | 1.1 | +23.9 ± 14.8 | 25.0 | 0.96 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +35.2 | 7.9 | 0.6 | +32.7 ± 14.4 | 33.3 | 0.70 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.5 | 7.8 | 0.2 | +49.7 ± 14.9 | 50.0 | 1.14 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +67.9 | 7.8 | 0.7 | +66.5 ± 15.7 | 66.7 | 1.45 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.0 | 7.9 | 1.0 | +83.3 ± 15.8 | 83.3 | 1.41 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +99.9 | 7.9 | 1.2 | +100.0 ± 16.5 | 100.0 | 1.27 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 7.7 | 0.0 | +0.0 ± 15.8 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +9.8 | 8.6 | 1.8 | +10.8 ± 14.1 | 7.9 | 1.80 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +11.5 | 8.3 | 1.5 | +8.6 ± 14.1 | 9.2 | 1.60 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +18.5 | 8.4 | 1.2 | +15.8 ± 14.1 | 16.8 | 1.12 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.0 | 8.4 | 1.4 | +23.6 ± 15.8 | 24.9 | 1.09 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.6 | 8.4 | 1.4 | +31.8 ± 15.3 | 33.2 | 1.13 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.1 | 8.5 | 1.2 | +48.7 ± 15.5 | 49.9 | 1.16 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.7 | 8.4 | 1.2 | +65.4 ± 13.8 | 66.6 | 1.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.4 | 8.5 | 1.2 | +82.1 ± 13.7 | 83.3 | 1.15 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.1 | 8.5 | 1.2 | +98.8 ± 13.8 | 100.0 | 1.15 |  |
| 1euro | offline | 1€ fwd-bwd | +3.1 | 8.5 | 1.2 | -1.1 ± 13.9 | 0.0 | 1.14 |  |
| Kalman | causal | KF | +7.2 | 8.8 | 1.4 | +1.1 ± 14.6 | 0.0 | 3.08 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.9 | 8.4 | 1.2 | +8.0 ± 13.7 | 8.6 | 1.27 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.6 | 8.1 | 0.9 | +17.4 ± 14.0 | 16.9 | 0.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +27.3 | 8.0 | 0.6 | +26.0 ± 14.3 | 25.2 | 0.60 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.9 | 7.9 | 0.8 | +34.2 ± 14.3 | 33.5 | 0.54 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.9 | 7.8 | 0.2 | +50.1 ± 15.1 | 50.0 | 0.22 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 7.7 | 0.0 | +66.7 ± 15.8 | 66.7 | 0.06 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 7.7 | 0.0 | +83.4 ± 15.7 | 83.3 | 0.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 7.7 | 0.0 | +100.0 ± 15.7 | 100.0 | 0.06 | O |
| Kalman | offline | RTS | +0.3 | 7.7 | 0.1 | -0.0 ± 15.7 | 0.0 | 0.07 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.6 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 273.9, p = 4.6e-58 (보폭 71개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 9.7e-13
- 1€ causal vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 7.3e-13
- KF vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 4.9e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 2.4e-13, Holm 보정 p = 2.4e-13
