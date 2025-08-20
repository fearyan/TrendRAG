@echo off
echo ==========================================
echo   Social Media RAG - Traditional Startup Script
echo ==========================================
echo.
echo NOTE: UV is now the recommended way to run this project!
echo For the best experience, use: start_uv.bat
echo.
echo This script uses the traditional pip/venv approach.
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements if needed
if not exist "venv\Lib\site-packages\streamlit" (
    echo Installing requirements...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install requirements
        pause
        exit /b 1
    )
)

REM Check if .env file exists
if not exist ".env" (
    if exist "env_example.txt" (
        echo Creating .env file from template...
        copy env_example.txt .env
        echo.
        echo WARNING: Please edit .env file with your API keys before running
        echo.
    )
)

REM Start the application
echo Starting Social Media RAG application...
echo The application will be available at: http://localhost:8501
echo Press Ctrl+C to stop the application
echo.

streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0

pause
