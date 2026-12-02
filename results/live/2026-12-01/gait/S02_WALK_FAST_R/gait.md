- 파일 1개, 출력 120.005 Hz, 참값 HS 106개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S02_WALK_FAST_R.csv -1 / -39

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.7 | 2.1 | 1.2 | +8.2 ± 18.8 | 0.0 | 7.08 |  |
| Butterworth | causal | BW causal fc=10 | +24.2 | 2.5 | 0.3 | +24.8 ± 12.5 | 23.7 | 3.67 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.7 | 2.1 | 1.2 | +15.8 ± 18.2 | 8.3 | 6.60 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +18.9 | 2.2 | 0.9 | +20.6 ± 14.4 | 16.7 | 4.71 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.5 | 2.4 | 0.6 | +27.9 ± 13.3 | 25.0 | 3.05 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.5 | 2.5 | 0.4 | +35.9 ± 12.7 | 33.3 | 2.24 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.2 | 2.8 | 0.1 | +52.4 ± 11.4 | 50.0 | 3.55 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.2 | 3.0 | 0.4 | +69.6 ± 10.6 | 66.7 | 4.46 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +85.0 | 3.2 | 0.6 | +87.4 ± 10.5 | 83.3 | 4.29 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.5 | 3.3 | 0.8 | +105.4 ± 10.6 | 100.0 | 3.77 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 2.7 | 0.0 | +3.2 ± 12.2 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +6.0 | 2.2 | 1.4 | +14.5 ± 15.6 | 0.0 | 9.31 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.5 | 2.1 | 1.0 | +13.8 ± 16.0 | 8.5 | 5.30 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.6 | 2.2 | 1.2 | +20.4 ± 15.6 | 16.6 | 4.87 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +28.1 | 2.2 | 1.2 | +28.4 ± 13.6 | 24.9 | 4.93 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.3 | 2.1 | 1.2 | +37.5 ± 12.8 | 33.3 | 5.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.8 | 2.1 | 1.2 | +54.0 ± 12.7 | 50.0 | 5.02 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.5 | 2.1 | 1.2 | +70.7 ± 13.2 | 66.7 | 4.99 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.2 | 2.1 | 1.2 | +87.5 ± 13.2 | 83.4 | 4.97 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +102.8 | 2.1 | 1.2 | +104.2 ± 13.2 | 100.0 | 4.97 |  |
| 1euro | offline | 1€ fwd-bwd | +2.9 | 2.1 | 1.2 | +4.3 ± 13.2 | 0.0 | 4.97 |  |
| Kalman | causal | KF | +5.9 | 2.2 | 0.9 | +7.2 ± 14.0 | 0.0 | 9.34 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.7 | 2.3 | 0.7 | +11.7 ± 13.4 | 8.8 | 3.88 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +18.0 | 2.5 | 0.4 | +19.1 ± 12.7 | 17.0 | 1.87 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.8 | 2.5 | 0.3 | +27.8 ± 12.5 | 25.3 | 1.85 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.5 | 2.6 | 0.3 | +35.6 ± 12.6 | 33.6 | 1.66 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.8 | 2.7 | 0.1 | +52.6 ± 13.6 | 50.1 | 0.67 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 2.7 | 0.0 | +70.0 ± 12.3 | 66.7 | 0.21 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 2.7 | 0.0 | +86.6 ± 12.2 | 83.3 | 0.24 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 2.7 | 0.0 | +103.3 ± 12.1 | 100.0 | 0.22 | O |
| Kalman | offline | RTS | +0.3 | 2.7 | 0.0 | +3.3 ± 12.1 | 0.0 | 0.22 | O |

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
