@echo off
call "%~dp0env.bat"
if "%~1"=="" (echo 사용: 2_export_usb.bat data\live\MMDD\dot\MMDD_S01_session.json & exit /b 1)
"%DOT_PY%" record\dot_session.py --usb-export "%~1" --parallel
"%ANA_PY%" record\dot_check.py "%~dp1." --map record\dot_sensors.json
