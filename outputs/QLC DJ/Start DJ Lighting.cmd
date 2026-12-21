@echo off
setlocal
set "PYTHONDONTWRITEBYTECODE=1"
set "DJ_PY=%~dp0..\runtime\Scripts\python.exe"
if not exist "%DJ_PY%" (
    echo Run INSTALL.cmd from the transfer kit to install QLC+ DJ Lighting.
    pause
    exit /b 1
)
"%DJ_PY%" "%~dp0start.py" %*
if errorlevel 1 pause
