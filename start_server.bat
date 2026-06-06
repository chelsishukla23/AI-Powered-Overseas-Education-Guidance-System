@echo off
echo ====================================================================
echo   University Recommendation System - Chatbot
echo ====================================================================
echo.
echo Starting the chatbot server...
echo.

cd /d "%~dp0"

REM Activate virtual environment and start server
call .venv\Scripts\activate.bat
python -m uvicorn backend.main:app --port 8000

pause
