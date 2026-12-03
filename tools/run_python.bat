@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0\.."
call :detect
if not errorlevel 1 goto run
where winget >nul 2>nul
if errorlevel 1 goto manual
 echo Python 3.10 or newer is required for the local server and deployment helper.
 echo No pip packages are needed. WinGet can install Python 3.12 for you.
choice /c YN /m "Install Python using Windows Package Manager"
if errorlevel 2 goto manual
winget install --id Python.Python.3.12 --exact --source winget --scope user
if errorlevel 1 goto manual
rem Existing CMD sessions may not see the updated PATH immediately.
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PYEXE=%LocalAppData%\Programs\Python\Python312\python.exe"
if defined PYEXE goto run
call :detect
if errorlevel 1 goto manual
:run
"%PYEXE%" %PYARG% tools\site_tools.py %*
exit /b %errorlevel%
:detect
set "PYEXE="
set "PYARG="
where py >nul 2>nul
if not errorlevel 1 (
 py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
 if not errorlevel 1 (
  set "PYEXE=py"
  set "PYARG=-3"
  exit /b 0
 )
)
where python >nul 2>nul
if not errorlevel 1 (
 python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
 if not errorlevel 1 (
  set "PYEXE=python"
  exit /b 0
 )
)
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
 set "PYEXE=%LocalAppData%\Programs\Python\Python312\python.exe"
 exit /b 0
)
exit /b 1
:manual
 echo Install Python 3.10 or newer from https://www.python.org/downloads/windows/ and reopen this launcher.
 echo If WinGet just installed Python, close this window and run the launcher again.
exit /b 1
