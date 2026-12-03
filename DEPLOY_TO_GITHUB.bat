@echo off
setlocal
cd /d "%~dp0"
call tools\run_python.bat deploy
pause
