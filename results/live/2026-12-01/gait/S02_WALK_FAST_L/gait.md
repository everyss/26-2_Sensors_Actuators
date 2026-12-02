- 파일 1개, 출력 120.005 Hz, 참값 HS 107개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_FAST_L.csv -0 / -17

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.0 | 5.7 | 1.6 | -4.8 ± 8.9 | 0.0 | 5.98 |  |
| Butterworth | causal | BW causal fc=10 | +24.1 | 6.1 | 0.5 | +21.7 ± 6.5 | 23.5 | 3.81 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.0 | 5.7 | 1.5 | +3.5 ± 8.3 | 8.3 | 5.58 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.1 | 5.8 | 1.1 | +12.5 ± 7.2 | 16.7 | 3.98 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.7 | 6.0 | 0.8 | +21.7 ± 6.6 | 25.0 | 2.60 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.6 | 6.1 | 0.5 | +30.9 ± 6.1 | 33.3 | 1.94 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.3 | 6.4 | 0.1 | +48.8 ± 5.6 | 50.0 | 3.12 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.3 | 6.6 | 0.5 | +66.4 ± 5.2 | 66.7 | 3.92 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +85.0 | 6.7 | 0.8 | +83.9 ± 4.9 | 83.3 | 3.75 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.5 | 6.9 | 1.0 | +101.3 ± 4.7 | 100.0 | 3.30 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 6.3 | 0.0 | +0.8 ± 5.9 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +6.6 | 5.7 | 1.5 | +7.0 ± 9.3 | 4.8 | 8.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.7 | 5.8 | 1.2 | +5.7 ± 9.1 | 8.5 | 4.36 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.6 | 5.7 | 1.3 | +13.4 ± 7.4 | 16.5 | 3.95 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.2 | 5.7 | 1.4 | +21.5 ± 5.9 | 24.9 | 3.98 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.4 | 5.7 | 1.3 | +29.4 ± 5.6 | 33.3 | 4.05 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.9 | 5.7 | 1.3 | +46.2 ± 6.7 | 50.0 | 4.06 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.6 | 5.7 | 1.3 | +63.7 ± 6.6 | 66.7 | 4.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.3 | 5.7 | 1.3 | +80.1 ± 6.6 | 83.3 | 4.00 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.0 | 5.7 | 1.3 | +96.8 ± 6.7 | 100.0 | 4.00 |  |
| 1euro | offline | 1€ fwd-bwd | +3.0 | 5.7 | 1.3 | -3.2 ± 6.7 | 0.0 | 4.00 |  |
| Kalman | causal | KF | +6.2 | 5.8 | 1.3 | -1.6 ± 6.2 | 0.0 | 8.10 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.8 | 5.8 | 1.0 | +5.8 ± 6.9 | 8.7 | 3.34 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.0 | 6.1 | 0.6 | +15.5 ± 6.6 | 16.9 | 1.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.8 | 6.1 | 0.4 | +24.1 ± 6.2 | 25.3 | 1.61 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.5 | 6.1 | 0.4 | +32.5 ± 6.6 | 33.6 | 1.44 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.9 | 6.3 | 0.1 | +51.1 ± 7.0 | 50.1 | 0.58 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 6.3 | 0.0 | +67.6 ± 5.9 | 66.7 | 0.17 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 6.3 | 0.0 | +83.9 ± 5.9 | 83.3 | 0.20 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 6.3 | 0.0 | +100.5 ± 5.8 | 100.0 | 0.18 | O |
| Kalman | offline | RTS | +0.3 | 6.3 | 0.0 | +0.3 ± 5.8 | 0.0 | 0.19 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.0 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 413.1, p = 4.1e-88 (보폭 107개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 1.1e-18
- 1€ causal vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 8.2e-19
- KF vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 5.5e-19
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 2.7e-19, Holm 보정 p = 2.7e-19
