@echo off
echo AI Placement Predictor - Starting...
echo.

echo Step 1: Activating virtual environment...
call .venv\Scripts\activate

echo.
echo Step 2: Installing Gemini AI...
pip install google-generativeai==0.8.6

echo.
echo Step 3: Starting server...
echo ========================================
echo 🤖 AI Placement Predictor with Gemini AI
echo 🔗 Frontend: http://localhost:5000
echo 🔗 Backend:  http://localhost:5000/api/health
echo ========================================
echo.

python app.py

pause