@echo off
REM 🚀 Social Media RAG - UV Startup Script for Windows
REM This script makes it super easy to run the project with UV on Windows

setlocal enabledelayedexpansion

REM Set title
title Social Media RAG - UV Startup

echo ==========================================
echo   Social Media RAG - UV Startup Script
echo ==========================================
echo.

REM Check if Python is installed
echo [INFO] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

REM Check Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [SUCCESS] Python %PYTHON_VERSION% detected ✓

REM Check if UV is installed
echo [INFO] Checking UV installation...
uv --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] UV not found, attempting to install...
    
    REM Try to install UV using pip
    echo [INFO] Installing UV using pip...
    pip install uv
    if errorlevel 1 (
        echo [ERROR] Failed to install UV via pip
        echo Please install UV manually:
        echo Visit: https://docs.astral.sh/uv/getting-started/installation/
        pause
        exit /b 1
    )
    echo [SUCCESS] UV installed successfully! ✓
) else (
    for /f "tokens=2" %%i in ('uv --version 2^>^&1') do set UV_VERSION=%%i
    echo [SUCCESS] UV detected: %UV_VERSION% ✓
)

REM Setup environment
echo [INFO] Setting up environment...

REM Check if .env file exists
if not exist ".env" (
    if exist ".env.example" (
        echo [WARNING] .env file not found, copying from .env.example
        copy .env.example .env >nul
        echo [WARNING] Please edit .env file with your API keys before running
    ) else (
        echo [WARNING] No .env file found. You may need to create one with your API keys
    )
) else (
    echo [SUCCESS] .env file found ✓
)

REM Create necessary directories
if not exist "chroma_db" mkdir chroma_db
if not exist "logs" mkdir logs
echo [SUCCESS] Directories created ✓

REM Check command line arguments
set CREATE_VENV=false
if "%1"=="--venv" set CREATE_VENV=true
if "%1"=="--help" goto show_help
if "%1"=="-h" goto show_help

REM Start the application
echo [INFO] Starting Social Media RAG with UV...
echo [SUCCESS] UV will automatically handle all dependencies! 🚀
echo.

if "%CREATE_VENV%"=="true" (
    echo [INFO] Creating virtual environment...
    uv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created ✓
    echo.
)

echo [INFO] Launching Streamlit application...
echo [INFO] The application will open at: http://localhost:8501
echo [INFO] Press Ctrl+C to stop the application
echo.

REM Run the application with UV
uv run streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0

pause
exit /b 0

:show_help
echo 🚀 Social Media RAG - UV Startup Script
echo.
echo Usage: %0 [OPTIONS]
echo.
echo Options:
echo   --venv        Create and use a virtual environment
echo   --help        Show this help message
echo.
echo Examples:
echo   %0                    # Quick start with UV
echo   %0 --venv            # Create venv and run
echo.
echo UV automatically handles:
echo   ✓ Dependency installation
echo   ✓ Virtual environment management
echo   ✓ Package resolution
echo   ✓ No manual setup required!
echo.
pause
exit /b 0

