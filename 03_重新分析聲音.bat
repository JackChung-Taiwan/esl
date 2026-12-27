@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
set TEMP=%CD%\09_Temp
set TMP=%TEMP%
.venv\Scripts\python.exe control.py analyze
if errorlevel 1 pause
