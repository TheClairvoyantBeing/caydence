@echo off
setlocal enabledelayedexpansion

echo ========================================================
echo YouTube Story Pipeline - Enterprise Setup (CUDA Enabled)
echo ========================================================

:: 0. SYSTEM CHECKS
echo [SYSTEM CHECK] Verifying Requirements...
set "PY_CMD="
py -3.11 --version >nul 2>&1
if !errorlevel! equ 0 ( set "PY_CMD=py -3.11" ) else (
    python --version 2>&1 | findstr "3.11" >nul
    if !errorlevel! equ 0 ( set "PY_CMD=python" )
)

if "!PY_CMD!"=="" (
    echo [ERROR] Python 3.11 is REQUIRED. Please install it.
    pause
    exit /b 1
)

:: 1. FFmpeg
where ffmpeg >nul 2>&1
if !errorlevel! neq 0 (
    echo [INSTALL] Installing FFmpeg...
    winget install -e --id Gyan.FFmpeg --accept-package-agreements
)

:: 2. Virtual Environment Cleanup
if not exist venv (
    echo [VENV] Creating virtual environment...
    !PY_CMD! -m venv venv
)

:: 3. GPU/CUDA TORCH INSTALLATION
echo [VENV] Activating and Installing GPU-enabled Torch...
call venv\Scripts\activate
python -m pip install --upgrade pip

:: Explicitly install CUDA-enabled Torch (CU124 is current stable)
echo [INSTALL] Installing CUDA 12.4 enabled Torch 2.6.0...
pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124 --force-reinstall

:: 4. Core Requirements
echo [INSTALL] Installing remaining dependencies...
pip install openai python-dotenv requests pydub numpy tqdm chatterbox-tts peft

:: 5. Validation
echo [CHECK] Validating CUDA Support...
python -c "import torch; print('CUDA Available: ' + str(torch.cuda.is_available())); print('Device Count: ' + str(torch.cuda.device_count()))"

echo.
echo ========================================================
echo SETUP FINISHED
echo ========================================================
echo.
echo IMPORTANT:
echo 1. Your NVIDIA API Key returned a '403 Forbidden'. 
echo    Please check if your key is valid or has credits at:
echo    https://build.nvidia.com/
echo.
echo 2. Restart your terminal to ensure FFmpeg is in path.
echo.
pause
