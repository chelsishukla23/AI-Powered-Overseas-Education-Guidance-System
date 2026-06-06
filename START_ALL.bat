@echo off
echo ====================================================================
echo   University Recommendation System
echo   Complete Setup - All Models Working
echo ====================================================================
echo.
echo This system includes:
echo   1. Graduate Recommendations (GRE-based KNN model)
echo   2. Undergraduate Recommendations (SAT-based scoring model)
echo   3. AI Chatbot (RAG-powered assistant)
echo.
echo Starting server on port 8000...
echo.
echo After server starts, open your browser to:
echo.
echo   HOME PAGE:        http://localhost:8000/
echo   GRADUATE MODEL:   http://localhost:8000/graduate
echo   UNDERGRADUATE:    http://localhost:8000/undergraduate
echo   AI CHATBOT:       http://localhost:8000/chatbot
echo   API DOCS:         http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo ====================================================================
echo.

cd /d "%~dp0"

REM Start server using the run_server.py script
.venv\Scripts\python.exe run_server.py

pause
