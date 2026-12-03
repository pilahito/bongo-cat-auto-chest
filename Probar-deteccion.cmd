@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python bongo_auto_visual.py --simulate
) else (
  py -3 bongo_auto_visual.py --simulate
)
if errorlevel 1 pause
