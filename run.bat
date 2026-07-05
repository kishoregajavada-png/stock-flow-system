@echo off
title Stocks Flow System Launcher
cls
echo ===================================================
echo             STOCKS FLOW SYSTEM LAUNCHER            
echo ===================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python was not found on your system!
    echo Please download and install Python from: https://www.python.org/
    echo Make sure to check the box "Add Python to PATH" during installation.
    echo.
    pause
    exit /b
)

:: Create .env if it doesn't exist
if not exist .env (
    echo [INFO] Creating .env file from template...
    copy .env.example .env >nul
    echo [SUCCESS] Created .env file!
    echo [WARNING] Please open .env and add your MongoDB Atlas URI when ready.
    echo           Currently running in OFFLINE local fallback mode (db.json).
    echo.
)

:: Install dependencies
echo [INFO] Installing required libraries from requirements.txt...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Some dependencies failed to install. We will attempt to run the server anyway.
    echo.
)

echo [SUCCESS] Dependencies checked and installed!
echo.
echo [INFO] Starting the Stocks Flow System server...
echo [INFO] Opening http://127.0.0.1:5000 in your browser...
echo.

:: Open default browser after a 2 second delay to let the server start
start "" "http://127.0.0.1:5000"

:: Start the python server
python main.py

pause
