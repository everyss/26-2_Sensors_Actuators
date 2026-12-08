# 최종 결론: 두 가지 버전

> **2026-12-08 갱신:** 본 분석을 12개 기록(3명 × 시속 2 · 4 km × 양다리)으로 다시 계산했다. S03 시속 3 km 기록은 영상 검증용으로만 쓴다. 아래 숫자는 14개 기록 기준이며, 최신 숫자는 `A_real/REPORT_A.md`, `B_semisynth/REPORT_B.md`, `docs/04_final_script_5min.md`의 표를 본다 (칼만: 방법 ① 19 ms, 방법 ② 9 · 9 · 10 ms).

같은 질문("정강이 자이로 HS 검출에서 얼마나 기다리면 사후 필터 수준이 되는가, d\*")을 두 방법으로 답했다.

| | **Version A — 실제 보행 자료** | **Version B — 반합성 잡음 분석** |
|---|---|---|
| 자료 | 3명 · 14 신호 · 1,234 걸음, 측정값 그대로 | 같은 14 신호의 실제 파형을 참값으로 두고 백색 잡음 + 착지 충격 주입 (낮음/중간/높음 × 난수 3) |
| 사후 수준 | 파형 오차 ≤ 원신호의 30 % 그리고 HS 흔들림 ≤ 사후 × 1.1 + 1 ms | RMSE ≤ 사후 최선 × 1.1 |
| **칼만 d\*** | **19 ms [18–19]** (13/14 신호) | **9 ms** (낮음·중간), **14 ms** (높음) (14/14) |
| Butterworth d\* | 도달 못 함 (기준 40 %면 35 ms) | 10 / 12 / 16 ms (14/14) |
| 1€ d\* | 공통 기준 0/14, **자체 사후 기준 22 ms** | 공통 0–12/14, 자체 4–11 ms |
| 같은 대기(17 ms) 오차 | 칼만 0.88 < 1€ 2.02 < BW 2.39 deg/s (칼만 최소 14/14, Friedman p = 2×10⁻⁶) | 칼만 3.71 < BW 4.02 (14/14) |
| 민감도 | fc 6–12 Hz → 칼만 19–26 ms, 기준 20 %면 50 ms; 속도·피험자별 18–19 ms | ±5 %면 칼만 18 · BW 13 ms (역전), ±10 % 이상에서 칼만 우위; 속도·피험자별 9 ms |
| 3명 통계 | 칼만 < BW · 1€ (Holm p < 0.001), 피험자별 d\* 18.0–18.7 ms | d\* Friedman p = 1.3×10⁻⁵, 칼만 < BW 13/14 (p = 0.002) |
| **결론** | 상용 IMU 실제 신호에서는 **칼만 고정지연 약 19 ms**(2 표본)가 사후 수준에 닿는 유일한 계열 | 잡음이 있으면 **칼만 9–14 ms, Butterworth 10–16 ms**. 잡음이 클수록 더 기다려야 함 |
| 강점 | 가정 없음, 실제 신호 | 참값을 정확히 앎, 잡음 영향을 체계적으로 봄 |
| 약점 | 기준(영위상 BW)이 칼만에 유리할 수 있음 → 자체 기준으로 보완 | 잡음 크기·모양이 가정, 참값이 BW형 평활에 유리 |

공통 결과 (두 버전 모두):
- **사전 필터**: 120 → 30 Hz 다운샘플 때 사전 필터가 있으면 오차가 41 % 줄었다 (14 신호, 22–52 %). 접힌 오차는 나중에 지울 수 없다.
- **참값 검증**: 발 IMU HS − 240 fps 영상 = +17 ± 4 ms (87 걸음). 정강이 HS는 발보다 일정하게 늦다 (정의 차이, 보정 가능).
- **가설 "약 20 ms면 사후 수준"**: 두 버전 모두 칼만으로 지지된다.

자세한 표와 그림:
- Version A: [`A_real/REPORT_A.md`](A_real/REPORT_A.md)
- Version B: [`B_semisynth/REPORT_B.md`](B_semisynth/REPORT_B.md)
- 발표 자료: `slides/final_presentation.pptx` (두 방법을 한 발표에 통합), 대본 `docs/04_final_script_5min.md`

다시 계산:
```bash
cd tools
python study_A.py metrics && python study_A.py report   # Version A (약 2분)
python study_B.py                                       # Version B (study/ 결과 종합)
python make_slide_figs.py                               # 공통 그림
python make_slide_figs2.py && cd ../slides && node build_merged.js <aspect2.json>
```
