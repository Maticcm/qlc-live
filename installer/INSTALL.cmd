@echo off
setlocal
cd /d "%~dp0"
title QLC Live - Setup
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if exist "%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe" set "PS=%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0Setup.ps1"
if errorlevel 1 (
 echo.
 echo Setup did not finish. See the message above and run INSTALL again.
 pause
 exit /b 1
)
echo.
echo Ready. Use the QLC Live shortcut on your desktop.
pause
