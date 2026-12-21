@echo off
cd /d "%~dp0"
"runtime\Scripts\python.exe" -B -X utf8 prepare.py --check
pause
