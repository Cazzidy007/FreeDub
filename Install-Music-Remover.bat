@echo off
setlocal
title FreeDub by Cazzidy007: music remover
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run Install.bat first.
  pause
  exit /b 1
)
echo.
echo  This adds "Keep music": it removes the original voices and keeps
echo  the background music and sound effects. It's a big download.
echo.
nvidia-smi >nul 2>nul
if errorlevel 1 (
  echo  No NVIDIA graphics card found: installing the CPU version ^(about 300 MB^).
  echo  It works, but a 25 minute video can take 20+ minutes to process.
  ".venv\Scripts\python.exe" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
) else (
  echo  NVIDIA card found: installing the fast GPU version ^(about 2.5 GB^).
  ".venv\Scripts\python.exe" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
  echo  Also adding GPU support for Whisper speech to text...
  ".venv\Scripts\python.exe" -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
)
".venv\Scripts\python.exe" -m pip install demucs==4.0.1
if errorlevel 1 (
  echo  Something didn't install. Check your internet and try again.
  pause
  exit /b 1
)
echo.
echo  Done! Pick "Keep music" in FreeDub.
pause
