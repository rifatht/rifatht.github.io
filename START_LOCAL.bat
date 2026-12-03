@echo off
setlocal
cd /d "%~dp0"
call tools\run_python.bat preview
if errorlevel 1 pause
