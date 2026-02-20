@echo off
echo ============================================
echo  Election Analytics Dashboard - Setup
echo ============================================
echo.

:: Backend setup
echo [1/3] Setting up Python backend...
cd /d "%~dp0\backend"

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt --quiet

:: Copy .env if not exists
if not exist ".env" (
    copy ".env.example" ".env"
    echo Created .env file from template
)

echo.
echo [2/3] Setting up React frontend...
cd /d "%~dp0\frontend"

echo Installing Node.js dependencies...
call npm install

echo.
echo [3/3] Generating sample data...
cd /d "%~dp0\backend"
call venv\Scripts\activate.bat
python -c "from app.simulator import generate_sample_csv; df = generate_sample_csv(50); df.to_csv('../sample_election_data.csv', index=False); print(f'Generated {len(df)} booth sample CSV')"

echo.
echo ============================================
echo  Setup Complete!
echo ============================================
echo.
echo To start the application:
echo   1. Run: start_backend.bat
echo   2. Run: start_frontend.bat (in new terminal)
echo   3. Open: http://localhost:3000
echo.
pause
