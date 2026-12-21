@echo off
cd /d "%~dp0"
"%~dp0..\runtime\Scripts\python.exe" -X utf8 -B -u live.py
if errorlevel 1 pause
