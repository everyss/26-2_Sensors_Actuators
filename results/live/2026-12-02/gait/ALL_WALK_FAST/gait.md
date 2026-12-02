- 파일 2개, 출력 120.005 Hz, 참값 HS 218개, fc = 10.0 Hz, 칼만 q = 313520 (R = 1.0), 고정지연 d = 1(8 ms), 2(17 ms), 3(25 ms), 4(33 ms), 6(50 ms), 8(67 ms), 10(83 ms), 12(100 ms)
- 참값: 같은 쪽 발 센서 HS/TO (같은 시계, 정강이와 일정한 시차는 제거)
- 사후 수준 판정: HS 지터 ≤ 사후 지터 × 1.10 + 1 ms, 그리고 파형 RMSE(사후 기준 대비) ≤ 원신호 RMSE × 0.30  (= 원신호가 사후 결과와 다른 정도를 70% 이상 줄임)
- 실효 지연은 사후(영위상) 대비 값이라 음수가 될 수 있음 (충격 파형을 덜 평활하면 극소가 더 일찍 잡힘)
- 참값 치우침(사후 기준 대비 중앙값, 제거 후 비교) HS / TO (ms): S03_WALK_FAST_L.csv +42 / +14; S03_WALK_FAST_R.csv +41 / -36

| 계열 | 시점 | 설정 | 실효 지연 (ms) | HS 지터 SD vs 참값 (ms) | HS 차이 SD vs 사후 (ms) | TO 오차 평균±SD (ms) | 파형 지연 D (ms) | 파형 RMSE (deg/s) | 사후 수준 |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| raw | raw | raw | +3.5 | 3.3 | 1.4 | -4.3 ± 25.0 | 0.0 | 4.98 |  |
| Butterworth | causal | BW causal fc=10 | +23.7 | 3.7 | 0.5 | +11.1 ± 20.8 | 23.4 | 3.62 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=1 | +11.7 | 3.3 | 1.4 | +4.1 ± 24.5 | 8.3 | 4.62 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=2 | +19.2 | 3.5 | 1.1 | +13.2 ± 19.6 | 16.7 | 3.22 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=3 | +26.7 | 3.8 | 0.9 | +21.0 ± 19.3 | 25.0 | 2.11 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=4 | +34.6 | 3.7 | 0.5 | +29.3 ± 18.7 | 33.3 | 1.72 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=6 | +51.4 | 3.8 | 0.1 | +44.6 ± 19.6 | 50.0 | 2.76 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=8 | +68.6 | 4.0 | 0.5 | +60.2 ± 18.9 | 66.7 | 3.36 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=10 | +85.5 | 4.1 | 0.8 | +79.8 ± 15.3 | 83.3 | 3.07 |  |
| Butterworth | fixed-lag | FIR fixed-lag d=12 | +101.8 | 4.2 | 1.0 | +98.5 ± 12.5 | 100.0 | 2.52 |  |
| Butterworth | offline | BW zero-phase | +0.0 | 3.8 | 0.0 | +0.0 ± 13.0 | 0.0 | 0.00 | O |
| 1euro | causal | 1€ causal | +6.6 | 3.3 | 1.5 | +6.0 ± 15.9 | 5.2 | 6.62 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=1 | +10.5 | 3.5 | 1.2 | +4.9 ± 15.2 | 8.5 | 3.42 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=2 | +19.2 | 3.4 | 1.4 | +13.3 ± 14.7 | 16.5 | 3.03 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=3 | +27.9 | 3.4 | 1.4 | +22.6 ± 12.0 | 24.8 | 3.07 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=4 | +36.2 | 3.5 | 1.3 | +29.6 ± 12.4 | 33.2 | 3.10 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=6 | +52.8 | 3.4 | 1.3 | +44.0 ± 19.0 | 50.0 | 3.07 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=8 | +69.5 | 3.5 | 1.3 | +63.2 ± 19.5 | 66.7 | 3.06 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=10 | +86.1 | 3.5 | 1.3 | +80.4 ± 14.2 | 83.3 | 3.05 |  |
| 1euro | fixed-lag | 1€ fwd-bwd lag d=12 | +102.8 | 3.5 | 1.3 | +96.9 ± 14.7 | 100.0 | 3.05 |  |
| 1euro | offline | 1€ fwd-bwd | +2.8 | 3.5 | 1.3 | -3.0 ± 14.6 | 0.0 | 3.04 |  |
| Kalman | causal | KF | +6.0 | 3.4 | 1.2 | -20.4 ± 12.7 | 0.0 | 6.34 |  |
| Kalman | fixed-lag | KF fixed-lag d=1 | +10.3 | 3.7 | 1.0 | -9.1 ± 20.2 | 8.6 | 2.60 |  |
| Kalman | fixed-lag | KF fixed-lag d=2 | +17.6 | 3.8 | 0.6 | +3.9 ± 21.7 | 16.9 | 1.28 | O |
| Kalman | fixed-lag | KF fixed-lag d=3 | +26.5 | 3.8 | 0.4 | +11.7 ± 20.8 | 25.2 | 1.29 | O |
| Kalman | fixed-lag | KF fixed-lag d=4 | +34.2 | 3.8 | 0.5 | +20.5 ± 21.4 | 33.5 | 1.15 | O |
| Kalman | fixed-lag | KF fixed-lag d=6 | +49.8 | 3.8 | 0.1 | +47.2 ± 20.6 | 50.1 | 0.46 | O |
| Kalman | fixed-lag | KF fixed-lag d=8 | +66.9 | 3.7 | 0.1 | +66.6 ± 13.3 | 66.7 | 0.15 | O |
| Kalman | fixed-lag | KF fixed-lag d=10 | +83.6 | 3.7 | 0.1 | +83.2 ± 12.8 | 83.3 | 0.17 | O |
| Kalman | fixed-lag | KF fixed-lag d=12 | +100.3 | 3.7 | 0.1 | +99.7 ± 12.8 | 100.0 | 0.16 | O |
| Kalman | offline | RTS | +0.3 | 3.7 | 0.1 | -0.4 ± 13.0 | 0.0 | 0.16 | O |

## 최소 지연 d* (계열별, 실시간 중 '사후 수준'을 처음 만족하는 설정)

- Butterworth: 조건 만족 설정 없음
- 1euro: 조건 만족 설정 없음
- Kalman: **17.6 ms** (KF fixed-lag d=2)

## 통계 (보폭별 HS 시점 오차, 같은 보폭끼리 대응)

- Friedman χ² = 850.2, p = 1e-182 (보폭 218개, 조건 5개)
- BW causal fc=10 vs 사후: Wilcoxon p = 1.6e-37, Holm 보정 p = 6.4e-37
- 1€ causal vs 사후: Wilcoxon p = 1.6e-37, Holm 보정 p = 4.8e-37
- KF vs 사후: Wilcoxon p = 1.6e-37, Holm 보정 p = 3.2e-37
- KF fixed-lag d=2 vs 사후: Wilcoxon p = 1.6e-37, Holm 보정 p = 1.6e-37
