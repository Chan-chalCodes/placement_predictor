@echo off
echo Setting up AI Placement Predictor...
echo.

echo Step 1: Creating virtual environment...
python -m venv .venv

echo.
echo Step 2: Activating virtual environment...
call .venv\Scripts\activate

echo.
echo Step 3: Installing dependencies...
pip install --upgrade pip
pip install flask==2.3.3
pip install flask-cors==4.0.0
pip install pandas==2.0.3
pip install numpy==1.24.3
pip install google-generativeai==0.3.2
pip install python-dotenv==1.0.0
pip install openpyxl==3.1.2
pip install scikit-learn==1.3.0

echo.
echo Step 4: Creating necessary directories...
if not exist "data" mkdir data
if not exist "models" mkdir models

echo.
echo Step 5: Checking Gemini API key...
if not exist ".env" (
    echo GEMINI_API_KEY=AIzaSyBoy6SggG3JaU3_AlFOi9kiBsABXGnlaF0 > .env
    echo .env file created with demo API key
)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To start the application:
echo 1. Activate virtual environment:
echo    .venv\Scripts\activate
echo 2. Run the app:
echo    python app.py
echo.
echo Or simply run: run.bat
echo.

pause