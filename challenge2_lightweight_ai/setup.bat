@echo off
echo ============================================================
echo   CHALLENGE 2: Ultra-Lightweight Client-Side AI
echo   Setup Script
echo ============================================================
echo.

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [2/3] Building lightweight model...
echo This may take a few minutes...
python model_builder.py
if %errorlevel% neq 0 (
    echo ERROR: Model building failed
    pause
    exit /b 1
)

echo.
echo [3/3] Converting to ONNX format...
python convert_to_onnx.py
if %errorlevel% neq 0 (
    echo ERROR: ONNX conversion failed
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   SETUP COMPLETE!
echo   
echo   To run the demo:
echo   python server.py
echo   
echo   Then open: http://localhost:5000
echo ============================================================
echo.
pause
