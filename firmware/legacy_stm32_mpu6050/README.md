# (사용 안 함) STM32 + MPU-6050 센서 노드

센서를 Movella DOT으로 바꾸면서 이 펌웨어는 쓰지 않는다. MPU-6050으로 되돌아가야 할 때를 대비해 남겨 둔다.
- 데이터 형식은 같으므로 `tools/analyze.py`, `tools/live_view.py --port`가 그대로 동작한다.
- 이 구성에서는 Arduino의 D7 펄스를 STM32 D3로 받아 이벤트를 기록한다.
