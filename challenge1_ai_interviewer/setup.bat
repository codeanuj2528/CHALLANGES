@echo off
echo ============================================================
echo   CHALLENGE 1: AI-Driven Automated Interviewer
echo   Setup Script
echo ============================================================
echo.

echo [1/4] Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [2/4] Checking for Tesseract OCR...
tesseract --version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Tesseract OCR not found!
    echo Please install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
    echo After installation, add it to your PATH
    pause
)

echo.
echo [3/4] Creating .env file...
if not exist .env (
    copy .env.example .env
    echo Created .env file - Please add your API keys!
) else (
    echo .env file already exists
)

echo.
echo [4/4] Setup complete!
echo.
echo ============================================================
echo   NEXT STEPS:
echo   1. Edit .env and add your OpenAI and Groq API keys
echo   2. Install Tesseract OCR if not already installed
echo   3. Run: python main.py
echo ============================================================
echo.
pause
