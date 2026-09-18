@echo off
echo ========================================
echo   Diabetes Assistant - Backend Start
echo ========================================
echo.

cd /d "%~dp0backend"
if errorlevel 1 (
    echo [ERROR] Cannot find backend directory
    pause
    exit /b 1
)

echo [1/2] Checking dependencies...
python -c "import flask, flask_cors, requests" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    python -m pip install flask flask-cors requests
) else (
    echo Dependencies OK
)

echo.
echo [2/2] Starting backend server...
echo.
echo Backend URL:  http://localhost:5000
echo Health check: http://localhost:5000/api/health
echo Frontend:     double-click index.html in project root
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

python app.py

pause
