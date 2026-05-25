@echo off
title DocApp - Appointment Booking System
echo ========================================
echo   DocApp - Starting Flask Server...
echo ========================================
echo.

:: Change to the script's directory
cd /d "%~dp0"

:: Open the app in the default browser
start http://127.0.0.1:5000

:: Start the Flask app
"C:\Program Files\Python313\python.exe" app.py

:: Keep window open if the app exits unexpectedly
echo.
echo Server stopped. Press any key to exit...
pause >nul
