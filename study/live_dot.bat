@echo off
call "%~dp0env.bat"
REM 사용: live_dot.bat R_THI R_SHK R_FT   (자리 생략하면 오른다리 3 개)
set ROLES=%*
if "%ROLES%"=="" set ROLES=R_THI R_SHK R_FT
start "" http://localhost:8765
"%DOT_PY%" live\live_server.py --roles %ROLES%
