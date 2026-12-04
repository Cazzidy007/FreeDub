@echo off
setlocal EnableExtensions
title FreeDub by Cazzidy007: setup
cd /d "%~dp0"
echo.
echo  ==========================================
echo    FreeDub by Cazzidy007: setup (about 5 min)
echo  ==========================================
echo.

rem ---------- 1. Python ----------
set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY (python --version >nul 2>nul && set "PY=python")
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if defined PY goto :have_python
echo  [1/4] Installing Python 3.12 (free, from python.org)...
winget --version >nul 2>nul
if not errorlevel 1 (
  winget install -e --id Python.Python.3.12 --scope user --silent --accept-source-agreements --accept-package-agreements
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest 'https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe' -OutFile '%TEMP%\python-setup.exe'"
  "%TEMP%\python-setup.exe" /quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1 Include_tcltk=1
)
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY (
  echo.
  echo  Python couldn't be installed automatically.
  echo  Install it from https://www.python.org/downloads/  ^(tick "Add python.exe to PATH"^),
  echo  then run Install.bat again.
  pause
  exit /b 1
)
:have_python
echo  [1/4] Python found.

rem ---------- 2. FreeDub's own Python folder ----------
if not exist ".venv\Scripts\python.exe" (
  echo  [2/4] Making FreeDub's private Python folder...
  %PY% -m venv .venv
  if errorlevel 1 (
    echo  Couldn't create it. Is Python 3.9 or newer installed?
    pause
    exit /b 1
  )
) else (
  echo  [2/4] FreeDub's Python folder is already there.
)

rem ---------- 3. Tools ----------
echo  [3/4] Installing FreeDub's tools (speech, voices, window)...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet --disable-pip-version-check
".venv\Scripts\python.exe" -m pip install -r requirements.txt --quiet --disable-pip-version-check
if errorlevel 1 (
  echo.
  echo  Something didn't install. Check your internet and run Install.bat again.
  pause
  exit /b 1
)

rem ---------- 4. ffmpeg ----------
set "FF="
where ffmpeg >nul 2>nul && set "FF=1"
if exist "ffmpeg\bin\ffmpeg.exe" set "FF=1"
if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe" set "FF=1"
if defined FF (
  echo  [4/4] ffmpeg found.
) else (
  echo  [4/4] Downloading ffmpeg ^(the video engine, about 90 MB^)...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile 'ffmpeg.zip'; Expand-Archive 'ffmpeg.zip' -DestinationPath 'ffmpeg_tmp' -Force; New-Item -ItemType Directory -Force 'ffmpeg' | Out-Null; $d = Get-ChildItem 'ffmpeg_tmp' -Directory | Select-Object -First 1; Move-Item (Join-Path $d.FullName 'bin') 'ffmpeg\bin' -Force; Remove-Item 'ffmpeg.zip','ffmpeg_tmp' -Recurse -Force"
  if not exist "ffmpeg\bin\ffmpeg.exe" (
    echo  ffmpeg didn't download. Get it from https://www.gyan.dev/ffmpeg/builds/ and put the bin folder in "%~dp0ffmpeg\bin".
  )
)

rem ---------- desktop shortcut ----------
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\FreeDub.lnk'); $s.TargetPath='%~dp0FreeDub.bat'; $s.WorkingDirectory='%~dp0'; $s.IconLocation='%~dp0assets\freedub.ico'; $s.WindowStyle=7; $s.Save()" >nul 2>nul

echo.
echo  ==========================================
echo    Done!  Open FreeDub from your desktop
echo    or double-click FreeDub.bat
echo  ==========================================
echo.
echo  Optional: Install-Music-Remover.bat keeps the background music
echo  of the original video (big download, best with an NVIDIA card).
echo.
pause
