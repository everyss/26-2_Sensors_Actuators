- 파일 1개, 출력 120.005 Hz, 참값 HS 109개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_FAST_L.csv +22 / -54

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.9 | 17.5 | 3.6 | +2.6 ± 15.9 | 0.0 | 5.02 |  |
| Butterworth | causal | BW causal fc=10 | +23.7 | 16.4 | 1.2 | +19.8 ± 13.4 | 23.3 | 3.40 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.9 | 17.5 | 3.5 | +10.8 ± 15.6 | 8.3 | 4.66 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +18.9 | 17.1 | 2.8 | +16.5 ± 15.3 | 16.7 | 3.26 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.4 | 16.8 | 2.2 | +23.2 ± 14.2 | 25.0 | 2.12 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.4 | 16.5 | 1.5 | +30.3 ± 13.1 | 33.3 | 1.59 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.7 | 15.8 | 0.6 | +45.0 ± 11.6 | 50.0 | 2.39 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +69.7 | 15.8 | 4.7 | +61.2 ± 10.9 | 66.7 | 2.94 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +87.3 | 16.9 | 7.0 | +78.4 ± 10.2 | 83.3 | 2.73 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +103.9 | 16.8 | 7.1 | +96.1 ± 9.7 | 100.0 | 2.32 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 15.9 | 0.0 | -0.2 ± 10.7 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +7.1 | 17.4 | 3.4 | +11.6 ± 12.8 | 5.6 | 6.00 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.4 | 17.3 | 3.2 | +10.6 ± 13.7 | 8.6 | 3.47 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.0 | 17.3 | 3.1 | +15.6 ± 12.4 | 16.5 | 3.01 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +27.9 | 17.3 | 3.2 | +20.7 ± 12.5 | 24.8 | 3.03 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.1 | 17.3 | 3.1 | +28.9 ± 13.8 | 33.2 | 3.07 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.6 | 17.2 | 3.0 | +49.1 ± 15.1 | 49.9 | 3.04 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.4 | 17.2 | 3.0 | +66.6 ± 14.4 | 66.6 | 3.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.0 | 17.2 | 3.0 | +83.0 ± 14.3 | 83.3 | 3.01 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +102.7 | 17.2 | 3.0 | +99.6 ± 14.4 | 100.0 | 3.00 |  |
| 1euro | offline | 1€ fwd-bwd | +2.7 | 17.2 | 3.0 | -0.3 ± 14.4 | 0.0 | 3.00 |  |
| Kalman | causal | KF | +6.0 | 17.3 | 3.2 | +2.6 ± 16.2 | 0.0 | 6.06 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.5 | 17.0 | 2.6 | +8.2 ± 15.2 | 8.6 | 2.55 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +17.6 | 16.5 | 1.6 | +14.8 ± 13.6 | 16.8 | 1.20 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.4 | 16.4 | 1.2 | +22.5 ± 13.2 | 25.2 | 1.17 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +33.9 | 16.3 | 1.2 | +31.4 ± 13.2 | 33.5 | 1.06 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.6 | 16.0 | 0.2 | +50.3 ± 11.6 | 50.0 | 0.43 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 16.0 | 0.2 | +66.5 ± 10.9 | 66.7 | 0.13 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 16.0 | 0.2 | +82.8 ± 10.9 | 83.3 | 0.15 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 16.0 | 0.2 | +99.5 ± 10.8 | 100.0 | 0.14 | O |
| Kalman | offline | RTS | +0.3 | 16.0 | 0.2 | -0.6 ± 10.8 | 0.0 | 0.14 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **17.6 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 423.0, p = 3e-90 (보폭 109개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 5.1e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 3.8e-19
- 1€ causal vs 사후: Wilcoxon p = 4.8e-19, Holm 보정 p = 9.6e-19
- KF vs 사후: Wilcoxon p = 9.4e-19, Holm 보정 p = 9.4e-19
