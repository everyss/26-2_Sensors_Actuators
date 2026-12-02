# 중간발표 계획: 정강이 자이로 1 채널 지연–정확도 연구

> **저장소 안 경로**: 이 폴더는 로컬 `Desktop/IMU_FILTER_STUDY` 사본이다. 원 코드의 `data/live/1201/dot` = 저장소 `../data/live/2026-12-01/dot`, `data/live/1202/dot` = `../data/live/2026-12-02/dot`. S03 측면 영상 (`IMG_0001.MOV`, 1.2 GB, 240 fps) 은 용량 때문에 빠짐; 영상에서 뽑은 추적 결과는 `results/video_S03/track.npz`. 종합 보고서 = [`results/_final/REPORT.md`](results/_final/REPORT.md).

중간발표 대본 (9 ~ 11 번 슬라이드) 그대로: 세 계열 × 세 처리 시점, 허용 지연 d 가 독립변수.

| 계열 | 인과 (d = 0) | 고정지연 (0 < d < ∞) | 사후 (d = ∞) |
|---|---|---|---|
| Butterworth | 2 차 IIR | 선형위상 FIR (탭 2d+1) | filtfilt (영위상) |
| 1€ | 1€ | 1€ + 창 d 만큼 뒤로 | 1€ 앞 + 뒤 |
| Kalman (등속) | 칼만 필터 | 고정지연 스무더 | RTS |

```powershell
python latency_study.py --synth                       # 참값 있는 합성 정강이 자이로 (실제 보행 모양 + 착지 충격 + 잡음 + fs+4 Hz 진동)
python latency_study.py data\live\1201\dot --events 영상판독.csv   # 인체 (영상 HS · TO 가 참값)
```

(파이썬 = `GAIT_PHASE_DETECTION\.venv\Scripts\python.exe`, 또는 `env.bat` 의 `%ANA_PY%`)

지표: 상호상관 실효 지연 D, D 맞춘 RMSE, HS · TO 바이어스 · 지터 · 실시간 검출 지연, 계산 비용,
d* = 사후 기준선 (계열 중 최선 사후 RMSE) 의 110 % + 0.5 deg/s 안에 드는 구성의 최소 실효 지연 D.
H1 (한 표본씩 = 일괄) · AAF 있음/없음 비교도 같이 나온다. 결과: `results/latency_*/summary.md`, `fig_tradeoff.png`, `fig_events.png`, `fig_waveforms.png`.

합성 (120 Hz, 3 개 신호) 예비 결과: d* = Kalman 17 ms (d = 8 ms), Butterworth 23 ms (인과 15 Hz),
1€ 는 이 격자에서 도달 못 함 → H3 (약 20 ms) 와 같은 범위. AAF 없으면 124 Hz 진동이 4 Hz 로 접혀
사후 최선 필터 뒤에도 14.0 deg/s 남음 (AAF 있음 2.9). D 에는 합성 AAF 지연 약 8 ms 가 포함됨.
검증: `python tests/test_sig1d.py` (H1, 고정지연 칼만 = 앞부분 RTS, 1€ 고정지연 정의, FIR 지연 = d).

**인체 녹화 때 꼭**: 정강이 센서 (R_SHK · L_SHK), 발이 보이게 100 fps 이상 영상, 매 시행 시작에
3 s 가만히 서기 → 발 쿵 (영상 · IMU 시간 맞추기). 영상에서 HS · TO 를 판독해 `trial,side,event,time_s`
(time_s 는 IMU 시각) CSV 로 만든다. 영상 없이 돌리면 기준이 영위상 버터워스라 버터워스 사후가 자기 자신과 비교된다.

**영상이 없을 때**: `--events foot` → 같은 다리 **발 센서** 로 HS (유각기 뒤 발 각속도 0 지남) · TO (밀기 최대) 를
정한다. 정강이와 다른 센서 · 같은 시계라 독립 기준 (발 IMU 이벤트는 힘판 대비 보통 ±10~20 ms).
정강이 기반 검출과 발 기반 이벤트 사이의 일정한 차이는 바이어스 (보정 가능) 로, 흔들림은 지터로 보고한다.

```powershell
python latency_study.py data\live\1201\dot --events foot --only S01_WALK
```

**반합성 잡음 주입 (`--inject low|mid|high`)**: DOT 자이로는 센서 안에서 이미 깨끗해서 사람 자료만으로는 필터 차이가
거의 안 보인다 (1201: 모든 계열 RMSE < 1 deg/s). 그래서 실제 보행 파형 (영위상 버터워스) 을 **참값** 으로 두고
백색 잡음 + 착지 충격 (발 센서 HS 시점에 30 Hz 감쇠 진동, τ 30 ms, 착지마다 ±30 %) 을 더해 필터를 비교한다.
이벤트 참값은 참값 파형의 이벤트라서 **필터 때문에 생긴 오차만** 잰다.

| 수준 | 백색 잡음 SD | 착지 충격 진폭 |
|---|---|---|
| low | 2 deg/s | 30 deg/s |
| mid | 5 deg/s | 80 deg/s (합성 실험과 같음) |
| high | 10 deg/s | 150 deg/s |

```powershell
python latency_study.py data\live\1201\dot --events foot --only S01_WALK S02_WALK_FAST S02_WALK_SLOW_2 --inject mid
```

**종합 결과 (S01 · S02 · S03): [`results/_final/REPORT.md`](results/_final/REPORT.md)** — 폴더 여러 개를 한 번에
(`latency_study.py data\live\1201\dot data\live\1202\dot ...`), 난수 `--seed`, 종합 `aggregate_latency.py`
(신호별 d* 분포 · 속도별 · H3 비율 · 그림 1~3), `aggregate_orientation.py` (확장 종합 · 그림 4).

**영상 검증 (`video/`)**: `track_foot.py` 가 측면 슬로모션에서 카메라 쪽 발 센서 (주황 로고) 와 신발 앞뒤 바닥을
프레임마다 추적 → `video_events.py` 가 영상 ↔ IMU 시각을 발 기울기 변화율 ↔ 발 각속도 상관으로 맞추고
(이벤트 정의와 독립), 영상 HS (발이 가장 앞, Zeni 2008) · TO (앞코 올라감) 로 발 IMU · 정강이 이벤트를 검증.
12-02 S03 NORM: 발 IMU − 영상 = HS +17 ± 4 ms, TO +6 ± 13 ms.

**제자리 180° 돌기 (`turn_eval.py`)**: TURN 녹화 (5 s 서기 ↔ 180° 돌기) 로 자세 필터 방위 비교
(돌기 각도 오차 · 두 번 돌고 되돌아옴 · 정지 표류).

---

# (확장) 자세 추정 필터 비교 — 대본 Q5 의 자이로–가속도 융합


보행 중 IMU 자세 추정 필터 9 종을 같은 원자료 (가속도 · 자이로 · 자기장) 에 돌려서
센서 안 Xsens 필터 (기준) 와 비교한다. 센서 자세 · 관절각 · 정지 표류 · 계산 시간을 본다.

| 이름 | 방식 | 센서 |
|---|---|---|
| GYRO | 자이로 적분만 (표류 기준선) | 6 축 |
| CF6 / CF9 | 상보 필터 (쿼터니언형, Valenti 2015 의 보정 쿼터니언, 고정 이득 `tau_acc`, `tau_mag`) | 6 / 9 |
| MAHONY6 / 9 | Mahony 2008 비선형 상보 (`kp`, `ki`) | 6 / 9 |
| MADGWICK6 / 9 | Madgwick 2011 경사 하강 (`beta`) | 6 / 9 |
| EKF6 / 9 | 쿼터니언 4 상태 확장 칼만 (`sigma_g`, `sigma_a`, `sigma_m`) | 6 / 9 |
| REF | DOT 센서 안 Xsens 필터 (General 프로필) | 기준 |

모든 필터는 같은 약속 (q = 센서→ENU, DOT 출력과 같음), 같은 초기 자세 (첫 1 s 가속도 · 자기장),
같은 전처리 (첫 1 s 정지 구간 평균 자이로 = 켜짐 편향, 모두에서 빼기. `--no-bias-init` 로 끔).

---

## 오늘 순서 (사람 보행 녹화)

PowerShell 에서 이 폴더로 이동: `cd $HOME\Desktop\IMU_FILTER_STUDY`

### 1. 녹화 (센서 안 120 Hz, 기존 `dot_session.py` 와 같은 도구)

```powershell
.\1_record.bat S01
```

`dot>` 프롬프트에서:

```
status                 배터리 · 펌웨어 확인
mag 15                 자기 왜곡 점검 (동기화 전에만)
sync                   PELV 기준 동기화 (약 14 s)
start TABLE            ← 센서 8 개를 책상 위에 가만히 60 s (정지 표류, 몸 흔들림 없음)
stop
  (센서 착용)
start WALK_SLOW        ← 조건마다: 시작 3 s 이상 똑바로 가만히 서기 → 걷기 2 분 → 끝에 3 s 가만히
stop
start WALK_NORM
stop
start WALK_FAST
stop
start TURN             ← 평지 걷기 + 180° 방향 바꾸기 여러 번 (1 분, 방위 오차 평가)
stop
start MAGDIST          ← 철제 물체 · 트레드밀 모터 · (exo 쓰면) 모터 가까이에서 걷기 (9 축 필터 자기 왜곡 민감도)
stop
start STATIC_STAND     ← 착용한 채 60 s 가만히 서기 (이름에 STATIC 이 있으면 정지 표류로 분석)
stop
quit
```

**꼭 지킬 것**
- 매 조건 시작 3 s 는 **똑바로 선 자세로 가만히**. 이 구간으로 초기 자세 · 자이로 편향 · 관절각 0° 를 잡는다.
- 조건 이름에 밑줄 OK (`WALK_NORM`). 속도를 이름에 넣어도 됨 (`WALK_3KMH`).
- 시간이 되면 조건마다 2~3 번 반복 (`WALK_NORM2` …).

### 2. 내보내기 (블루투스, 기본)

```powershell
.\2_export_ble.bat data\live\1201\dot\1201_S01_session.json data\live\1201\dot\1201_S02_session.json
```

- 세션 기록 여러 개를 한 번에 받는다. 센서마다 한 번 연결해 모든 세션의 녹화를 차례로 받고, 8 개 센서는 동시에.
- 같은 세션에 같은 조건 이름이 두 번 이상이면 `_1`, `_2` 를 붙여 따로 저장 (안 붙이면 나중 것이 앞 것을 덮어씀).
- 중간에 끊기면 같은 명령을 다시 실행 → 끝까지 받은 파일은 건너뛰고 나머지만 받는다.
- 속도: 녹화 1 s 에 약 3.5 s (8 개 동시라도 센서마다 그 속도). 센서는 독에서 빼고 켜 둔다.
- 끝나면 자동으로 `dot_check.py` 가 표본 수 · 빠진 패킷 · 동기화 여부를 보여 준다.
- USB 거치대로 받기 (`2_export_usb.bat`) 도 남겨 둠. PELV(M) 는 USB 응답이 없음.

### 2b. 센서를 제자리에 붙였는지 확인

```powershell
%ANA_PY% check_placement.py data\live\1201\dot --subject S01
```

허벅지 · 정강이 · 발 구분 (각속도 크기, 디딤기에 발이 멈춰 있는 비율, 착지 충격), 같은 다리 묶기
(정강이 유각기 중간에 같은 다리 발만 움직임, 허벅지 위상), 좌우 (센서 면 방향 · 골반 회전) 를 신호로 본다.

### 3. 분석

```powershell
.\3_analyze.bat data\live\1201\dot
```

→ `results\1201_S01\` 에 `summary.md`, `orientation.csv`, `joints.csv`, `static.csv`, `cost.csv`, 그림 (`fig_*.png`).

### 4. 파라미터 튜닝 (공정한 비교)

한 피험자 · 한 조건에서 고른 값을 나머지 전체에 그대로 쓴다 (같은 자료로 튜닝 · 평가하면 과적합).

```powershell
.\4_tune.bat data\live\1201\dot --only WALK_NORM --out params\tuned_S01.json
.\3_analyze.bat data\live\1202\dot --params params\tuned_S01.json
```

논문에는 **기본값 결과와 튜닝 결과를 둘 다** 싣는 것을 권장.
`params\tuned_1130_S08.json` = 11-30 S08 자료로 미리 고른 값 (출발점으로 쓸 수 있음).

### 5. 여러 피험자 모으기

```powershell
.\5_report.bat
```

→ `results\_report\`: 조건 × 필터 평균 ± SD 표, 기울기 오차 상자그림, 보행 주기 (발뒤꿈치 닿기 = 0 %) 관절각 그림,
피험자 3 명 이상이면 Friedman 검정.

---

## 실시간 3D 보기 (데모 · 영상)

```powershell
.\live_dot.bat R_THI R_SHK R_FT        # 실제 센서 (블루투스 실시간 60 Hz, 5 개 이하 권장)
.\live_replay.bat data\live\1201\dot --cond WALK_NORM   # 녹화 다시 재생 (센서 필요 없음)
```

브라우저 `http://localhost:8765` 가 열린다. 필터마다 한 칸, 카메라 공유 (마우스로 돌리기).
- 켜자마자 1 s 가만히 → 자동 보정 (그 자세 = 0). 다시 하려면 **자세 보정** (C), 필터를 처음부터 = **필터 다시 시작** (R).
- **보기**: `다리` (골반 · 허벅지 · 정강이 · 발 사슬, 무릎 축으로 옆모습 방향을 자동으로 맞춤) / `센서 상자` (센서 1~3 개, 3D 프린트 모형에 붙일 때).
- 아래 그래프: 관절각 또는 센서별 기울기 오차 (기준 대비), 지난 10 s.
- 칸 위 숫자 = Xsens 대비 기울기 오차 평균 (움직일수록 차이가 드러남).
- 실시간 원자료는 `data\live_logs\<MMDD>\` 에 CSV 로 저장 → `3_analyze.bat` 로 그대로 분석 가능.
- 영상: Win + Alt + R (Xbox Game Bar) 또는 OBS 로 브라우저 창 녹화.

**주의**: 센서 안 녹화와 실시간 전송은 동시에 안 된다. 녹화 세션을 `quit` 한 뒤 실시간을 켠다.
논문 자료는 120 Hz 센서 안 녹화로, 실시간은 데모용.

3D 프린트 모형으로 영상 찍을 때: 센서를 모형에 붙이고 `live_dot.bat R_SHK` (센서 하나) → `센서 상자` 보기.
모형을 손으로 돌리면 9 칸이 동시에 따라 돌고, 6 축 필터는 시간이 지나며 방위가 흐르는 것이 보인다.

---

## 지표

| 지표 | 뜻 |
|---|---|
| 기울기 오차 (tilt) | 센서에서 본 '위' 방향 사이 각. 방위 약속과 무관해서 가장 공정 |
| 방위 오차 (heading) | 지구 z 축 둘레 차이 (시작 1 s 의 고정 차이 뺌). 6 축 필터는 계속 흐르는 게 정상 |
| 자세 오차 (attitude) | 시작 방위만 맞춘 뒤 전체 회전 각 |
| 관절각 | 이웃 센서 상대 회전 → 시작 선 자세 = 0 → 기준의 주 회전 축 (PCA) 성분. RMSE · ROM 오차 · 상관 r |
| 정지 표류 | 조건 이름에 STATIC/TABLE: 시작 대비 기울기 · 방위 변화 (기준 불필요) |
| 계산 시간 | 표본당 µs (파이썬, 같은 PC 에서 상대 비교만) |

**한계**: 기준 (REF) 은 Xsens 의 필터이지 참값이 아니다. "Xsens 와의 일치도" 로 보고하거나,
참값이 필요하면 광학 모션캡처 또는 **알려진 각도의 3D 프린트 지그** (예: 0 / 30 / 60 / 90° 홈에 센서 상자 끼우기) 로
따로 정확도 실험을 추가한다.

---

## 폴더

```
imufilt/        필터 · 쿼터니언 · 지표 · CSV 읽기 · 합성 자료 (numpy 만, Python 3.10~3.13)
record/         녹화 도구 (GAIT_PHASE_DETECTION/dataset/live_tools 에서 복사, 내용 그대로)
live/           실시간 서버 + 브라우저 3D 보기 (three.js, 인터넷 필요)
tests/          합성 자료 (참값 있음) 로 필터 구현 검증:  python tests/test_filters.py
params/         튜닝 결과 JSON
results/        분석 결과
data/           녹화 (record 가 data/live/<MMDD>/dot 에 저장)
run_compare.py  tune.py  report.py
```

파이썬 환경은 기존 것을 그대로 쓴다 (`env.bat` 에 경로):
- `DOT_PY` = `GAIT_PHASE_DETECTION\dataset\.venv_dot` (Python 3.10 + Movella DOT PC SDK) → 녹화 · 실시간
- `ANA_PY` = `GAIT_PHASE_DETECTION\.venv` (Python 3.13 + scipy · matplotlib) → 분석 · 재생

## 확인한 것 (2026-12-01)

- 합성 자료 (참값, 자이로 편향 0.3~0.5 °/s, 90° 회전): 보정 필터 모두 기울기 수렴, 9 축은 방위 유지,
  자기 왜곡 구간에서 9 축 방위가 흔들리고 6 축은 영향 없음 → `tests/test_filters.py` 통과.
- 11-30 S08 WITHOUTEXO (8 센서, 81 s) 실제 자료: 기울기 오차 1.9~4.0° (보정 필터), 무릎 RMSE 1.1~2.8°,
  GYRO 는 켜짐 편향 때문에 수십 도 표류. 결과: `results/1130_S08_default/summary.md`, `results/_report/`.
- Mahony 의 적분항 (`ki`) 은 6 축에서 보행 가속도를 편향으로 잘못 쌓아 방위가 크게 흐를 수 있어 기본값 0
  (Madgwick 의 참고 구현과 같음). 튜닝으로 다시 고를 수 있다.
- 실시간 서버: 재생 모드로 브라우저 확인. SDK 연결 경로는 블루투스 검색까지 확인 (센서 켜고 실제 연결은 아직).
