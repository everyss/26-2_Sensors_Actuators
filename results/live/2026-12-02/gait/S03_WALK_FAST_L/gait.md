- 파일 1개, 출력 120.005 Hz, 참값 HS 109개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_FAST_L.csv +42 / +14

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +2.3 | 3.4 | 1.2 | -8.3 ± 45.1 | 0.0 | 4.40 |  |
| Butterworth | causal | BW causal fc=10 | +23.1 | 4.0 | 0.4 | -2.0 ± 33.7 | 23.3 | 3.69 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +10.5 | 3.4 | 1.2 | +0.3 ± 44.0 | 8.3 | 4.07 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +18.1 | 3.7 | 1.1 | +9.3 ± 34.0 | 16.7 | 2.81 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +25.9 | 4.0 | 0.9 | +16.5 ± 33.0 | 25.0 | 1.87 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +33.9 | 3.9 | 0.6 | +24.0 ± 31.4 | 33.3 | 1.65 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.3 | 4.3 | 0.2 | +37.4 ± 32.3 | 50.0 | 2.73 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.9 | 4.6 | 0.6 | +52.1 ± 30.3 | 66.7 | 3.27 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +85.9 | 4.7 | 0.9 | +75.3 ± 23.7 | 83.3 | 2.93 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +102.5 | 4.9 | 1.1 | +96.6 ± 17.7 | 100.0 | 2.33 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 4.3 | 0.0 | +0.0 ± 19.5 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +5.3 | 3.2 | 1.5 | +2.3 ± 24.9 | 5.2 | 6.43 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +9.2 | 3.6 | 1.2 | +1.4 ± 25.2 | 8.5 | 3.01 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +17.9 | 3.5 | 1.3 | +8.3 ± 22.5 | 16.5 | 2.66 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +26.6 | 3.5 | 1.2 | +18.8 ± 18.7 | 24.8 | 2.70 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +34.9 | 3.5 | 1.2 | +25.6 ± 19.5 | 33.2 | 2.74 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +51.5 | 3.5 | 1.2 | +37.6 ± 32.0 | 50.0 | 2.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +68.2 | 3.5 | 1.2 | +59.1 ± 33.2 | 66.7 | 2.71 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +84.9 | 3.5 | 1.2 | +76.9 ± 22.7 | 83.3 | 2.70 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +101.5 | 3.5 | 1.2 | +93.2 ± 23.5 | 100.0 | 2.69 |  |
| 1euro | offline | 1€ fwd-bwd | +1.6 | 3.5 | 1.2 | -6.7 ± 23.4 | 0.0 | 2.69 |  |
| Kalman | causal | KF | +4.7 | 3.3 | 1.3 | -43.3 ± 20.4 | 0.0 | 5.77 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +9.3 | 3.9 | 1.1 | -27.1 ± 33.8 | 8.6 | 2.33 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +16.9 | 4.0 | 0.6 | -10.4 ± 35.0 | 16.8 | 1.18 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.0 | 4.0 | 0.4 | -3.5 ± 33.7 | 25.2 | 1.21 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +33.8 | 4.0 | 0.4 | +5.5 ± 35.0 | 33.5 | 1.07 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.9 | 4.3 | 0.1 | +42.9 ± 35.0 | 50.1 | 0.42 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.8 | 4.1 | 0.1 | +66.3 ± 20.2 | 66.7 | 0.13 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.5 | 4.1 | 0.1 | +82.7 ± 19.3 | 83.3 | 0.15 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.2 | 4.1 | 0.1 | +99.2 ± 19.1 | 100.0 | 0.14 | O |
| Kalman | offline | RTS | +0.2 | 4.1 | 0.1 | -1.0 ± 19.4 | 0.0 | 0.14 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **16.9 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 422.9, p = 3.1e-90 (보폭 109개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 5.1e-19
- 1€ causal vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 3.8e-19
- KF vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 2.6e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.3e-19, Holm 보정 p = 1.3e-19
