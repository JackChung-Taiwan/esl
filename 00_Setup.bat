@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist 09_Temp mkdir 09_Temp
set "TEMP=%CD%\09_Temp"
set "TMP=%TEMP%"
set "PIP_CACHE_DIR=%TEMP%\pip"
where ffmpeg >nul || goto fail
where ffprobe >nul || goto fail
if not exist .venv\Scripts\python.exe (
 where py >nul 2>&1
 if errorlevel 1 (python -m venv .venv) else (py -3.11 -m venv .venv)
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe -m pip check || goto fail
.venv\Scripts\python.exe install.py || goto fail
echo Ready. Run 01 to start.
exit /b 0
:fail
echo Check Python 3.11, FFmpeg, FFprobe and internet access.
if not "%1"=="--ci" pause
exit /b 1
