@echo off
setlocal
cd /d "%~dp0"
echo SecondLook - open http://127.0.0.1:8771 when ready. Ctrl+C stops the server.
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" app.py
) else (
  python app.py
)
if errorlevel 1 pause
