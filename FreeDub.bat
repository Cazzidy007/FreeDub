@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
  echo FreeDub isn't set up yet. Starting Install.bat...
  call Install.bat
)
start "" ".venv\Scripts\pythonw.exe" "%~dp0FreeDub.pyw"
