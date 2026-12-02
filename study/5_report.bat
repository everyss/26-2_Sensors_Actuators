@echo off
call "%~dp0env.bat"
"%ANA_PY%" report.py results %*
start "" results\_report
