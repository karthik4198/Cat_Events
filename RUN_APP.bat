@echo off
cls
echo ============================================================
echo   Anniversary Event Application - Server Startup
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo [1/4] Checking Python... OK
echo.

REM Check certificates
if exist "certs\cert.pem" (
    echo [2/4] SSL certificates found... OK
    echo       HTTPS will be enabled automatically
) else (
    echo [2/4] SSL certificates not found
    echo       Generating certificates...
    python generate_cert.py
    if errorlevel 1 (
        echo ERROR: Failed to generate certificates
        pause
        exit /b 1
    )
    echo       Certificates generated... OK
)
echo.

echo [3/4] Starting Flask application...
echo.

REM Clear any existing USE_HTTPS to let auto-detection work
set USE_HTTPS=

echo [4/4] Server is starting...
echo.
echo ============================================================
echo   IMPORTANT INSTRUCTIONS:
echo ============================================================
echo.
echo   1. Wait for "Running on https://..." message
echo   2. Open browser and go to: https://localhost:5000
echo   3. Browser will show security warning - this is NORMAL
echo   4. Click "Advanced" then "Proceed to localhost"
echo.
echo ============================================================
echo.

python run.py

if errorlevel 1 (
    echo.
    echo ============================================================
    echo   ERROR: Server failed to start
    echo ============================================================
    echo.
    echo   Check the error messages above
    echo   Try running: python simple_run.py
    echo.
)

pause

