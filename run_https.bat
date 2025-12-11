@echo off
REM Quick script to run the app with HTTPS on Windows

echo Checking for SSL certificates...

if not exist "certs\cert.pem" (
    echo Certificates not found. Generating...
    python generate_cert.py
    if errorlevel 1 (
        echo Failed to generate certificates.
        pause
        exit /b 1
    )
)

echo.
echo Starting server with HTTPS...
echo Access at: https://localhost:5000
echo.

set USE_HTTPS=True
python run.py

pause

