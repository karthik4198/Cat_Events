@echo off
echo ========================================
echo   Anniversary Event App - HTTPS Server
echo ========================================
echo.

REM Check if certificates exist
if not exist "certs\cert.pem" (
    echo Generating SSL certificates...
    python generate_cert.py
    echo.
)

echo Starting server...
echo.
echo IMPORTANT: Use HTTPS, not HTTP!
echo.
echo Local access: https://localhost:5000
echo Network access: https://YOUR_IP:5000
echo.
echo NOTE: Browser will show security warning
echo       Click "Advanced" then "Proceed"
echo.
echo ========================================
echo.

REM Set HTTPS to auto-enable
set USE_HTTPS=
python run.py

pause

