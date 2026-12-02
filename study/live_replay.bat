@echo off
call "%~dp0env.bat"
if "%~1"=="" (echo 사용: live_replay.bat data\live\MMDD\dot [--cond WALK_NORM] [--speed 1] & exit /b 1)
start "" http://localhost:8765
"%ANA_PY%" live\live_server.py --replay %* --loop
