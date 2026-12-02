@echo off
call "%~dp0env.bat"
if "%~1"=="" (echo 사용: 1_record.bat S01   [피험자 번호] & exit /b 1)
"%DOT_PY%" record\dot_session.py --map record\dot_sensors.json --subject %~1
