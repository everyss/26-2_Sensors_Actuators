@echo off
call "%~dp0env.bat"
if "%~1"=="" (echo 사용: 4_tune.bat data\live\MMDD\dot --only WALK_NORM --out params\tuned_S01.json & exit /b 1)
"%ANA_PY%" tune.py %*
