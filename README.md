# 26-2 센서 및 액추에이터: 기말 프로젝트

**주제**: IMU 신호에 고정지연 필터를 적용한 저지연 보행 이벤트 검출 (실시간 · 고정지연 · 사후 필터의 정확도–지연 비교)

## 최종 결과 · 기말발표 (5분)

| 경로 | 내용 |
|---|---|
| [`results/FINAL_TWO_VERSIONS.md`](results/FINAL_TWO_VERSIONS.md) | **두 버전 결론 비교** (A: 실제 자료 / B: 반합성 잡음) |
| [`results/A_real/REPORT_A.md`](results/A_real/REPORT_A.md) | Version A: d\* (공통·자체 기준), 민감도(fc·기준·속도·피험자), 3명 통계 |
| [`results/B_semisynth/REPORT_B.md`](results/B_semisynth/REPORT_B.md) | Version B: 잡음 수준별 d\*, 자체 기준, 민감도, 통계 |
| `slides/센서및액츄에이터기말발표_final.pptx` | **기말발표 최종본 10장** (IRLab 템플릿, 방법 ② 결과 영상 포함, 발표자 노트) — `slides/edit_template.py`로 생성 |
| `slides/final_presentation.pptx` | (이전) 템플릿 적용 전 통합본 9장 |
| [`docs/04_final_script_5min.md`](docs/04_final_script_5min.md) | 5분 대본 |
| [`results/REVIEW_2026-12-02.md`](results/REVIEW_2026-12-02.md) | 전체 검토, 재실험 권장 |

## 최종 프로젝트 (1주 실행, 센서: Movella DOT)

| 경로 | 내용 |
|---|---|
| [`docs/03_final_week_plan.md`](docs/03_final_week_plan.md) | **1주 실행 계획**: D1–D7 시간표, 실험 E1–E5 설계, 지표 정의, 발표 구성, 라이브 데모 시나리오, 위험 관리 |
| [`docs/lab_notebook.md`](docs/lab_notebook.md) | 실험 노트 양식 (보정값, 실험 기록) |
| [`hardware/`](hardware/README.md) | 정강이 모사 벤치 리그 + 바늘 표시기: OpenSCAD 원본, STL, BOM, 조립, 배선, 보정 |
| [`firmware/rig_arduino/`](firmware/rig_arduino/rig_arduino.ino) | Arduino Uno: 서보 보행 패턴, 충격, 진동모터, 이벤트 시각(E/T 줄), 동기 LED·서보 꿈틀, 바늘 서보 2개 |
| [`firmware/legacy_stm32_mpu6050/`](firmware/legacy_stm32_mpu6050/README.md) | (사용 안 함) 예전 STM32 + MPU-6050 센서 노드 |
| [`tools/`](tools/) | `dot_tools.py` DOT 기록·정리·앱 CSV 가져오기 · `live_view.py --dot` 실시간 화면·바늘 · `analyze.py` 분석 · `video_events.py` 영상 참값 · `bench_sim.py` 가상 데이터 · `filters.py` 기준 구현(배치 + 실시간) |
| [`study/`](study/README.md) | **DOT 인체 실험 전체 분석** (S01–S03, 대본 계획 + 자세 필터 확장, 영상 검증): 종합 보고서 [`study/results/_final/REPORT.md`](study/results/_final/REPORT.md) · 원자료 `data/live/2026-12-01`, `2026-12-02` |
| [`results/sim/`](results/sim/README.md) | 가상 데이터로 돌려 본 리허설 출력 (실제 결과 아님) |

```bash
pip install numpy scipy matplotlib pyserial pyqtgraph PyQt5 opencv-python   # + Movella DOT PC SDK (Movella 배포)
cd tools
python dot_tools.py scan                                                     # DOT 연결 확인
python dot_tools.py stream --sec 60 --rig-port COM6 --rig-cmd P3 --sync --out ../data/E3_C2_r1.csv
python live_view.py --dot --rig-port COM6 --axis x --sign -1                 # 데모
python bench_sim.py dot --raw-out ../data/sim/d.raw.csv && python dot_tools.py prepare ../data/sim/d.raw.csv --out ../data/sim/d.csv && python live_view.py --replay ../data/sim/d.csv   # 장비 없이
```

## 중간발표

| 경로 | 내용 |
|---|---|
| [`docs/01_midterm_plan.md`](docs/01_midterm_plan.md) | 연구 계획서: 아이디어 변경 이유, 가설, 필터 식, 하드웨어, 실험 설계, 지표, 일정, 위험 요소 |
| [`docs/02_midterm_script_5min.md`](docs/02_midterm_script_5min.md) | 중간발표(재발표) 5분 대본: 슬라이드 8장 + 시간 배분, 예상 질문 |
| [`slides/midterm_presentation.pptx`](slides/midterm_presentation.pptx) | 중간발표 PowerPoint (8장, 발표자 노트 포함) |
| [`sim/prelim_sim.py`](sim/prelim_sim.py) | 예비 시뮬레이션 (합성 보행 신호에서 사전·고정지연·사후 비교) |
| [`sim/results_table.md`](sim/results_table.md) | 예비 시뮬레이션 결과 표 |
