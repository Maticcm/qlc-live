@echo off
setlocal
set "PSModulePath="
cd /d "%~dp0"
title QLC Live - Install or Update
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if exist "%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe" set "PS=%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0Update.ps1" -InstallIfMissing %*
if errorlevel 1 (
 echo.
 echo Setup did not finish. See the message above and run INSTALL again.
 pause
 exit /b 1
)
echo.
echo Ready. Start Stream Deck, select QLC Live XL and open the QLC Live shortcut.
pause
