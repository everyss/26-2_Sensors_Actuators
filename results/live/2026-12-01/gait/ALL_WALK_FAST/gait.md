- 파일 4개, 출력 120.005 Hz, 참값 HS 430개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S01_WALK_FAST_L.csv +22 / -54; S01_WALK_FAST_R.csv +22 / -37; S02_WALK_FAST_L.csv -0 / -17; S02_WALK_FAST_R.csv -1 / -39

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +4.4 | 10.8 | 2.1 | -1.9 ± 17.5 | 0.0 | 5.77 |  |
| Butterworth | causal | BW causal fc=10 | +24.3 | 10.7 | 0.7 | +18.7 ± 14.7 | 23.5 | 3.52 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +12.5 | 10.8 | 2.0 | +6.1 ± 17.2 | 8.3 | 5.37 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.6 | 10.8 | 1.5 | +13.0 ± 15.8 | 16.7 | 3.81 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +27.0 | 10.8 | 1.1 | +20.7 ± 15.1 | 25.0 | 2.48 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.8 | 10.7 | 0.8 | +28.8 ± 14.6 | 33.3 | 1.84 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.4 | 10.6 | 0.2 | +45.2 ± 13.7 | 50.0 | 2.88 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.5 | 10.7 | 1.6 | +62.1 ± 13.3 | 66.7 | 3.60 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +85.3 | 11.0 | 2.4 | +79.6 ± 13.0 | 83.3 | 3.42 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.6 | 11.0 | 2.5 | +97.1 ± 12.9 | 100.0 | 2.99 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 10.6 | 0.0 | -2.8 ± 13.8 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +7.5 | 10.9 | 2.1 | +7.0 ± 16.1 | 4.0 | 7.27 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +11.1 | 10.8 | 1.7 | +6.2 ± 16.3 | 8.6 | 4.14 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.7 | 10.7 | 1.7 | +12.7 ± 15.4 | 16.5 | 3.70 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.6 | 10.8 | 1.9 | +20.0 ± 14.6 | 24.9 | 3.73 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.8 | 10.8 | 1.8 | +28.6 ± 14.6 | 33.2 | 3.79 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +53.3 | 10.7 | 1.7 | +46.2 ± 15.2 | 50.0 | 3.78 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.9 | 10.7 | 1.7 | +63.3 ± 15.1 | 66.7 | 3.75 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.6 | 10.7 | 1.7 | +80.0 ± 15.1 | 83.3 | 3.74 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +103.3 | 10.7 | 1.7 | +96.6 ± 15.2 | 100.0 | 3.74 |  |
| 1euro | offline | 1€ fwd-bwd | +3.3 | 10.7 | 1.7 | -3.3 ± 15.2 | 0.0 | 3.73 |  |
| Kalman | causal | KF | +6.6 | 10.8 | 1.7 | -0.9 ± 15.7 | 0.0 | 7.48 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +11.3 | 10.8 | 1.5 | +5.1 ± 15.5 | 8.7 | 3.11 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.3 | 10.8 | 0.9 | +12.9 ± 14.8 | 16.9 | 1.49 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.9 | 10.7 | 0.7 | +21.3 ± 14.6 | 25.3 | 1.47 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.6 | 10.7 | 0.7 | +29.6 ± 14.7 | 33.6 | 1.32 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.8 | 10.6 | 0.1 | +47.1 ± 14.7 | 50.1 | 0.54 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 10.6 | 0.1 | +63.9 ± 13.9 | 66.7 | 0.16 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 10.6 | 0.1 | +80.4 ± 13.9 | 83.3 | 0.19 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 10.6 | 0.1 | +97.1 ± 13.8 | 100.0 | 0.17 | O |
| Kalman | offline | RTS | +0.3 | 10.6 | 0.1 | -3.0 ± 13.8 | 0.0 | 0.17 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **18.3 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 1659.7, p = 0 (보폭 430개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 3.4e-72, Holm 보정 p = 1.4e-71
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 3.4e-72, Holm 보정 p = 1e-71
- KF vs 사후: Wilcoxon p = 6.7e-72, Holm 보정 p = 1.3e-71
- 1€ causal vs 사후: Wilcoxon p = 7e-72, Holm 보정 p = 7e-72
