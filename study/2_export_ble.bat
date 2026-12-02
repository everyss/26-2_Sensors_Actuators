@echo off
call "%~dp0env.bat"
REM 블루투스로 받기. 세션 여러 개 한 번에, 8 개 동시. 센서는 독에서 빼고 켜 두기.
REM 사용: 2_export_ble.bat data\live\1201\dot\1201_S01_session.json data\live\1201\dot\1201_S02_session.json
if "%~1"=="" (echo 사용: 2_export_ble.bat ^<세션.json^> [^<세션2.json^> ...] & exit /b 1)
"%DOT_PY%" record\dot_session.py --ble-export %* --batch 8
"%ANA_PY%" record\dot_check.py "%~dp1." --map record\dot_sensors.json
