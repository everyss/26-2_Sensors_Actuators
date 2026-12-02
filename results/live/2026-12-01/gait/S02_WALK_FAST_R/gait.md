- 파일 1개, 출력 120.005 Hz, 참값 HS 106개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_FAST_R.csv +38 / -39

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.8 | 2.6 | 1.1 | +1.8 ± 4.6 | 0.0 | 7.08 |  |
| Butterworth | causal | BW causal fc=10 | +24.1 | 1.8 | 0.3 | +21.0 ± 3.7 | 23.7 | 3.67 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.9 | 2.4 | 1.0 | +9.6 ± 4.8 | 8.3 | 6.60 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.0 | 2.1 | 0.7 | +16.5 ± 4.2 | 16.7 | 4.71 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.5 | 1.9 | 0.5 | +24.0 ± 4.0 | 25.0 | 3.05 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.4 | 1.9 | 0.3 | +32.4 ± 4.6 | 33.3 | 2.24 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.2 | 1.7 | 0.1 | +49.1 ± 5.2 | 50.0 | 3.55 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.2 | 1.7 | 0.3 | +66.9 ± 6.5 | 66.7 | 4.46 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +84.9 | 1.7 | 0.4 | +85.4 ± 8.1 | 83.3 | 4.29 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.5 | 1.7 | 0.6 | +103.6 ± 8.8 | 100.0 | 3.77 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 1.6 | 0.0 | -0.0 ± 6.6 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +6.1 | 2.7 | 1.1 | +8.7 ± 3.7 | 0.0 | 9.31 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.5 | 2.1 | 0.8 | +8.3 ± 4.0 | 8.5 | 5.30 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.7 | 2.3 | 1.1 | +14.9 ± 4.7 | 16.6 | 4.87 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.2 | 2.3 | 1.1 | +24.7 ± 5.9 | 24.9 | 4.93 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.4 | 2.2 | 1.0 | +34.9 ± 5.8 | 33.3 | 5.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.9 | 2.2 | 0.9 | +50.8 ± 4.2 | 50.0 | 5.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.6 | 2.2 | 1.0 | +67.4 ± 4.5 | 66.7 | 4.99 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.3 | 2.2 | 1.0 | +84.3 ± 4.4 | 83.4 | 4.97 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +102.9 | 2.2 | 1.0 | +100.9 ± 4.5 | 100.0 | 4.97 |  |
| 1euro | offline | 1€ fwd-bwd | +3.0 | 2.2 | 1.0 | +1.0 ± 4.5 | 0.0 | 4.97 |  |
| Kalman | causal | KF | +6.0 | 2.0 | 0.7 | +3.8 ± 3.9 | 0.0 | 9.34 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.7 | 2.0 | 0.6 | +7.8 ± 3.8 | 8.8 | 3.88 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.0 | 1.9 | 0.4 | +15.3 ± 3.8 | 17.0 | 1.87 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.7 | 1.9 | 0.3 | +24.1 ± 4.2 | 25.3 | 1.85 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.3 | 1.9 | 0.3 | +31.9 ± 4.2 | 33.6 | 1.66 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.8 | 1.6 | 0.1 | +48.4 ± 5.8 | 50.1 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 1.6 | 0.0 | +66.4 ± 6.5 | 66.7 | 0.21 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 1.6 | 0.0 | +83.1 ± 6.2 | 83.3 | 0.24 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 1.6 | 0.0 | +99.9 ± 6.1 | 100.0 | 0.22 | O |
| Kalman | offline | RTS | +0.3 | 1.6 | 0.0 | -0.1 ± 6.1 | 0.0 | 0.22 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.0 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 403.2, p = 5.7e-86 (보폭 106개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 4e-19, Holm 보정 p = 1.6e-18
- 1€ causal vs 사후: Wilcoxon p = 4e-19, Holm 보정 p = 1.2e-18
- KF vs 사후: Wilcoxon p = 4e-19, Holm 보정 p = 8e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 4e-19, Holm 보정 p = 4e-19
