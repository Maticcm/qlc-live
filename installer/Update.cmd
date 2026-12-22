@echo off
setlocal
set "PSModulePath="
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Update.ps1" %*
if errorlevel 1 (pause & exit /b 1)
pause
