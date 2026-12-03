@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo Lecture Study Agent is not installed. Follow the setup steps in README.md.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m lsa.cli prepare --pick-files
set "result=%errorlevel%"
pause
exit /b %result%
