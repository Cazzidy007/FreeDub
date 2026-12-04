@echo off
cd /d "%~dp0"
echo Updating FreeDub's tools...
".venv\Scripts\python.exe" -m pip install -r requirements.txt --upgrade --quiet --disable-pip-version-check
echo Done. To get a new FreeDub version, download the latest release and copy your freedub_settings.json into it.
pause
