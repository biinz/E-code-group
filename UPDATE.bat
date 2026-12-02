@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 update.py
) else (
  python update.py
)
if errorlevel 1 echo Update stopped. Check the message above.
pause
