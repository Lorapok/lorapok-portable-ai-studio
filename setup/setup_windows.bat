@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0\.."

echo === Lorapok Portable AI Studio (Windows Setup) ===

where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: Python 3 is required. Install from https://www.python.org/downloads/
  pause
  exit /b 1
)

where ollama >nul 2>&1
if %errorlevel%==0 (
  ollama list | findstr /i "dolphin-local" >nul 2>&1
  if errorlevel 1 (
    if exist "..\Portable_Uncensored_LLM\Modelfile" (
      echo Registering dolphin-local in Ollama...
      pushd "..\Portable_Uncensored_LLM"
      ollama create dolphin-local -f Modelfile
      popd
    )
  ) else (
    echo Ollama model dolphin-local: OK
  )
) else (
  echo Ollama not found. Install from https://ollama.com for local chat.
)

echo.
echo For fast Image/Video Gen without an NVIDIA GPU:
echo Open setup\colab_comfyui.ipynb in Google Colab (T4 GPU)
echo and paste the printed trycloudflare.com URL into Settings -^> ComfyUI URL.
echo.
echo Starting Lorapok AI Studio at http://127.0.0.1:8765/
python server.py 8765
pause
