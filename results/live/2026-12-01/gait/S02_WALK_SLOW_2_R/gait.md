- 파일 1개, 출력 120.005 Hz, 참값 HS 73개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_SLOW_2_R.csv +11 / +4

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +7.5 | 13.3 | 5.5 | +0.3 ± 27.5 | 0.0 | 3.33 |  |
| Butterworth | causal | BW causal fc=10 | +26.0 | 6.7 | 15.3 | +20.0 ± 24.8 | 23.4 | 1.99 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +14.8 | 15.9 | 3.8 | +8.6 ± 27.4 | 8.3 | 3.12 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +23.5 | 8.0 | 8.4 | +15.3 ± 26.9 | 16.7 | 2.25 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +29.9 | 6.9 | 5.9 | +21.9 ± 26.3 | 25.0 | 1.49 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +36.5 | 6.7 | 15.4 | +29.8 ± 25.3 | 33.3 | 1.07 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.0 | 8.1 | 1.4 | +45.4 ± 23.1 | 50.0 | 1.51 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +66.5 | 8.6 | 2.0 | +61.5 ± 21.8 | 66.7 | 1.87 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +82.3 | 8.5 | 2.9 | +78.9 ± 21.0 | 83.3 | 1.77 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +98.2 | 7.9 | 3.3 | +97.1 ± 20.4 | 100.0 | 1.53 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 7.9 | 0.0 | -1.9 ± 23.7 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +12.9 | 7.6 | 7.4 | +12.0 ± 24.2 | 7.0 | 3.06 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +15.2 | 7.5 | 10.6 | +9.8 ± 25.5 | 8.9 | 2.32 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +22.3 | 7.2 | 6.5 | +15.5 ± 24.6 | 16.7 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +32.0 | 7.2 | 6.0 | +20.9 ± 24.4 | 24.9 | 1.80 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +40.6 | 7.3 | 6.7 | +28.4 ± 24.1 | 33.2 | 1.84 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +56.9 | 7.3 | 7.5 | +43.6 ± 24.5 | 50.0 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +73.6 | 7.3 | 7.0 | +61.4 ± 24.9 | 66.7 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +90.3 | 7.3 | 7.3 | +78.8 ± 25.2 | 83.3 | 1.85 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +107.0 | 7.4 | 7.5 | +96.0 ± 25.5 | 100.0 | 1.85 |  |
| 1euro | offline | 1€ fwd-bwd | +7.0 | 7.4 | 7.5 | -4.0 ± 25.4 | 0.0 | 1.84 |  |
| Kalman | causal | KF | +11.4 | 8.4 | 27.0 | +1.4 ± 27.5 | 0.0 | 4.03 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +14.8 | 6.9 | 5.7 | +7.9 ± 26.2 | 8.6 | 1.72 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +20.4 | 6.7 | 3.3 | +14.4 ± 25.2 | 16.9 | 0.81 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +28.4 | 6.9 | 2.4 | +22.6 ± 24.8 | 25.2 | 0.78 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +33.5 | 24.4 | 2.0 | +31.0 ± 24.9 | 33.5 | 0.71 |  |
| Kalman | fixed-lag | KF fixed-lag d=6 | +50.4 | 7.2 | 5.0 | +48.0 ± 24.2 | 50.0 | 0.30 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +67.0 | 7.0 | 1.6 | +64.8 ± 23.8 | 66.7 | 0.09 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.8 | 7.0 | 1.6 | +81.5 ± 23.8 | 83.3 | 0.10 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.4 | 7.2 | 1.1 | +98.1 ± 23.8 | 100.0 | 0.09 | O |
| Kalman | offline | RTS | +0.5 | 7.1 | 1.5 | -1.9 ± 23.8 | 0.0 | 0.09 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **20.4 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 280.1, p = 2.1e-59 (보폭 72개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 6.6e-13
- 1€ causal vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 5e-13
- KF vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 3.3e-13
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.7e-13, Holm 보정 p = 1.7e-13
