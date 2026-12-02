# IMU 필터 지연–정확도 연구: 종합 결과 (2026-12-02)

중간발표 계획: 정강이 시상면 자이로 1 채널, 3 계열 (Butterworth · 1€ · Kalman) × 3 처리 시점
(인과 d = 0 / 고정지연 0 < d < ∞ / 사후 d = ∞). 확장: 자세 추정 필터 (6 축 vs 9 축).

## 0. 자료

| 피험자 | 날짜 | 걷기 (트레드밀) | 그 밖 | 영상 |
|---|---|---|---|---|
| S01 | 12-01 | SLOW 2 km/h, FAST 4 km/h | TABLE, TURN, STATIC_STAND | 없음 |
| S02 | 12-01 | SLOW 2 km/h (2 번째 본 녹화), FAST 4 km/h | TABLE, TURN, STATIC_STAND | 없음 |
| S03 | 12-02 | SLOW 2, **NORM 3**, FAST 4 km/h | TABLE, TURN, STATIC_STAND | NORM: iPhone 15 Pro 240 fps, 오른쪽 옆 |

- Movella DOT 8 개 (PELV, 좌우 THI · SHK · FT, BACK), 120 Hz, 같은 시계로 동기화.
- 확인 (모든 녹화): 120 Hz, 빠진 표본 0. TABLE 에서 8 개를 함께 쳤을 때 충격 시점이 0~1 표본 (8 ms) 안.
  센서 자리 (좌우 · 같은 다리 묶기) 전부 이름표와 맞음 (`check_placement.py`).
- 걷기 신호 = 7 녹화 × 좌우 정강이 = **14 신호**.

**계획에서 바뀐 점**: 속도 3 단계 → S01 · S02 는 2 단계 (SLOW · FAST), S03 만 3 단계.
영상 → 인체 이벤트 참값은 **같은 다리 발 IMU**, 영상은 S03 NORM 한 녹화로 그 참값을 검증.

## 1. H1 — 표본 하나씩 (MCU 식) = 한꺼번에 계산

같은 2 차 IIR 을 DF2T 로 표본마다 계산한 것과 일괄 계산의 최대 차이 **4.6 × 10⁻¹³ deg/s** (부동소수점 반올림 수준).
→ 오프라인으로 잰 필터 성능이 그대로 실시간 (MCU) 성능. **H1 지지.**

## 2. 지연–정확도 (실제 보행 파형 + 잡음 주입)

DOT 자이로는 센서 안에서 이미 걸러져 깨끗하다 (Winter 차단 21~28 Hz, 잡음 ≈ 0.4~1.7 deg/s).
그래서 실제 파형을 참값으로 두고 잡음 (백색) + 착지 충격 (발 IMU HS 시점에 30 Hz 감쇠 진동) 을 더해 비교했다
(low 2/30, mid 5/80, high 10/150 deg/s; 난수 3 번).

**d\*** = 신호마다 '사후 최선 RMSE의 ±10 %' 안에 드는 가장 짧은 **실효 지연 D** (상호상관, ms).
중앙값 [사분위], 14 신호 × 3 난수 = 42.

| 잡음 | 사후 최선 RMSE | Kalman | Butterworth | 1€ |
|---|---|---|---|---|
| low | 1.70 deg/s | **9** [9–9] | 10 [10–10] | 도달 못 함 (0/42) |
| mid | 3.64 deg/s | **9** [9–9] | 12 [11–13] | 도달 못 함 (18/42) |
| high | 6.07 deg/s | **14** [10–18] | 16 [14–20] | 18 [18–19] (37/42) |

허용 범위를 바꿔도 (민감도): Kalman 은 ±5 % 면 18~25 ms, ±20 % 면 9~10 ms. Butterworth 는 8~50 ms.
1€ 는 엄격할수록 도달 못 함.

**H3 (≈ 20 ms 고정지연이면 사후 수준)**: 허용 지연 d ≤ 25 ms (3 표본) 로 ±10 % 안에 드는 신호 비율
= Kalman **100 %**, Butterworth **100 %**, 1€ 0~88 % (모든 잡음 수준). → **H3 지지 (Kalman · Butterworth)**.

속도별 (mid): Kalman 은 SLOW · NORM · FAST 모두 9 ms, Butterworth 11~13 ms → 속도 영향 작음.
피험자별도 같은 양상 (S01 · S02 · S03 모두 Kalman 9 ms).

![](fig1_tradeoff_levels.png)
![](fig2_dstar_levels.png)

**이벤트 지터 (mid)**: 인과 Kalman · 1€ 는 착지 충격에 흔들려 HS 지터 ≈ 16 ms → 고정지연 17~25 ms 에서
Kalman 4 ms, 1€ 7~8 ms.
인과 Butterworth 는 지연이 크지만 일정해서 지터는 작음 (≈ 4 ms) → **지연 (보정 가능) 과 지터 (보정 불가) 는 다른 문제**.
TO 지터는 어느 필터든 ≈ 23 ms: 정강이 자이로의 TO 골이 얕아 검출 정의 자체의 한계.

![](fig3_event_jitter.png)

**합성 신호 (참값 완전히 앎, 120 Hz)**: d\* Kalman 17 ms, Butterworth 23 ms, 1€ 도달 못 함 — 같은 순서.
**AAF**: 124 Hz 진동이 4 Hz 로 접혀 들어오면 사후 최선 필터로도 못 지움: 남는 오차 AAF 있음 2.9 vs 없음 14.0 deg/s
→ **앨리어싱은 표본화 뒤에 못 고친다** (AAF 는 센서 · MCU 단계에서).

## 3. 실제 DOT 자료 (잡음 주입 없음)

- 파형: 세 계열 모두 인과 출력의 지연 맞춘 RMSE ≤ 1.3 deg/s (정강이 봉우리 ≈ 300 deg/s, 0.5 % 미만).
  → **상용 IMU 출력에선 필터 선택보다 '얼마나 기다리느냐 (d)' 가 결과를 정한다.**
- 정강이 자이로 이벤트 − 발 IMU 이벤트 (인과 Kalman):

| 속도 | 신호 | HS 차이 | HS 지터 | TO 차이 | TO 지터 |
|---|---|---|---|---|---|
| SLOW 2 km/h | 6 | +68 ms | 9.4 ms | +20 ms | 36.9 ms |
| NORM 3 km/h | 2 | +68 ms | 8.0 ms | +57 ms | 31.5 ms |
| FAST 4 km/h | 6 | +55 ms | 4.4 ms | −4 ms | 28.6 ms |

정강이 HS 는 일정하게 늦고 (보정 가능), 빠를수록 흔들림이 작다. TO 는 흔들림이 커서 정강이 1 채널로는 불안정.

![](fig0_real_waveforms.png)

## 4. 영상 검증 (S03 NORM, 오른발, 240 fps)

- 시각 맞추기 (이벤트 정의와 독립): 영상에서 잰 발 기울기 변화율 ↔ 발 IMU 각속도 상호상관 → 영상 = IMU + 12.449 s.
  확인: 트레드밀에서 내려설 때 IMU 최대 충격 ↔ 영상 소리 최대가 31 ms 안.
- 영상 이벤트: 발 센서 (주황 로고) 를 프레임마다 추적.
  HS = 발이 가장 앞에 온 순간 (Zeni 2008; 근접 프레임으로 이 무렵 뒤꿈치가 벨트에 닿아 있음 확인),
  TO = 앞코가 벨트에서 올라가기 시작한 순간.

| IMU 방법 | HS: IMU − 영상 (n) | TO: IMU − 영상 (n) |
|---|---|---|
| **발 IMU** (이 연구의 인체 참값) | **+17 ± 4 ms** (87) | **+6 ± 13 ms** (88) |
| 정강이 자이로, 사후 | +85 ± 7 ms (88) | +46 ± 25 ms (88) |
| 정강이, 인과 Kalman (출력 시각) | +88 ± 7 | +53 ± 21 |
| 정강이, 인과 Butterworth 15 Hz | +100 ± 7 | +58 ± 25 |
| 정강이, 인과 1€ | +92 ± 7 | +54 ± 22 |
| 정강이, 고정지연 Kalman d = 25 ms | +112 ± 7 | +76 ± 23 |

→ **발 IMU 이벤트는 영상과 20 ms 안 (흔들림 4~13 ms)** → 영상 없이 쓴 참값이 타당.
→ 정강이 이벤트의 늦음 = 검출 정의 (≈ 85 ms, 일정) + 필터 지연 (인과 2~15 ms, 고정지연 + d). 흔들림은 필터와 거의 무관.
→ 정강이 TO 는 두 골 사이를 오가서 분포가 둘로 갈림 (그림 오른쪽).

![](fig5_video_events.png)

## 5. 확장 (Q5): 자세 추정 필터 — 6 축 vs 9 축

파라미터는 11-30 다른 피험자로 맞춘 값을 그대로 (이번 자료에 처음 적용). S01 · S02 · S03 평균.

| 필터 | 180° 돌기 오차 | 돌기 뒤 정지 표류 | 걷기 기울기 RMSE (vs Xsens) | 계산 (µs/표본, 파이썬) |
|---|---|---|---|---|
| CF6 | 4.4° | 0.53 °/s | 2.9° | 20 |
| Mahony6 | 4.3° | 0.63 °/s | **1.9°** | 16 |
| Madgwick6 | 4.4° | 0.50 °/s | 2.2° | 29 |
| EKF6 | 5.1° | 0.53 °/s | 2.8° | 116 |
| CF9 | 54.7° | 5.56 °/s | 3.4° | 31 |
| Mahony9 | 15.9° | 3.38 °/s | 2.8° | 29 |
| Madgwick9 | 29.9° | 5.81 °/s | 3.5° | 52 |
| EKF9 | 33.6° | 4.28 °/s | 3.7° | 134 |
| Xsens (센서 안) | **3.7°** | **0.42 °/s** | — | — |

- **실내 · 트레드밀 옆 자기장 왜곡**: 9 축은 180° 돌기를 16~55° 틀리게 보고, 서 있는 동안 왜곡된 북쪽으로 3~6 °/s 끌려간다.
  6 축은 돌기 오차 4~5° (사람이 도는 각도 자체의 흔들림 수준). (S01 은 녹화 전 자기장 점검에서 왼다리 센서 3 개 불합격.)
- 기울기는 모든 필터가 2~4° 로 비슷 (중력 보정은 다 잘 됨).
- 긴 걷기 (2~3 분) 동안의 방위는 9 축이 Xsens 와 더 가깝다 (9~12° vs 6 축 41~75°): 6 축은 방위가 천천히 흐름.
  → **짧은 시간 · 자기장 왜곡 환경 = 6 축, 긴 시간 절대 방위 = 9 축 + 자기 왜곡 거르기 (Xsens 처럼)**.

![](fig4_orientation.png)

## 6. 계산 비용 (파이썬 인과형, µs/표본)

2 차 IIR 0.8 · 1€ 1.1 · Kalman (등속 2 상태) 22~42. 상대 비교용. MCU 실측은 STM32 단계에서.

## 7. 한계와 다음 단계

1. 잡음 주입의 크기 · 모양은 **가정** → 벤치 (서보 정강이 모형) · STM32 원신호로 실제 잡음을 재서 맞출 것.
2. 영상 검증은 1 명 · 1 속도 · 오른발 · 측면 1 대. HS 참값은 Zeni (발 가장 앞) 방법 (문헌상 힘판 대비 ±20 ms 안팎).
   청바지 밑단이 뒤꿈치를 가려 '뒤꿈치 닿음' 을 직접 재지는 못함 → 다음엔 반바지 또는 밑단을 걷고, 뒤꿈치 표지.
3. 1€ · Kalman 파라미터는 격자 탐색. 칼만은 등속 2 상태만.
4. 자세 필터 기준 (Xsens) 은 참값이 아님. 180° 돌기도 사람 각도 ± 몇 도.
5. MCU 실시간 (H1 의 하드웨어 확인 · 계산 시간 · AAF 유무) 은 STM32 / 벤치에서 남음.

## 재현

```powershell
python latency_study.py data\live\1201\dot data\live\1202\dot --events foot --only S01_WALK_FAST S01_WALK_SLOW S02_WALK_FAST S02_WALK_SLOW_2 S03_WALK --out results\latency_ALL_foot
python latency_study.py <같은 폴더> --events foot --only <같은 조건> --inject mid --seed 0 --out results\latency_ALL_inject_mid_s0
python aggregate_latency.py --tol 0.10 --tol-abs 0
python video\track_foot.py data\live\1202\video\IMG_0001.MOV --out results\video_S03\track.npz
python video\video_events.py results\video_S03\track.npz data\live\1202\dot --cond 1202_S03_WALK_NORM --side R
python turn_eval.py data\live\1201\dot data\live\1202\dot --params params\tuned_1130_S08.json
python run_compare.py data\live\1202\dot --only S03_ --params params\tuned_1130_S08.json --out results\orient_S03
python aggregate_orientation.py
```
