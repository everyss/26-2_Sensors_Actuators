@echo off
call "%~dp0env.bat"
if "%~1"=="" (echo 사용: 3_analyze.bat data\live\MMDD\dot [--params params\tuned.json] & exit /b 1)
"%ANA_PY%" run_compare.py %* --plot
