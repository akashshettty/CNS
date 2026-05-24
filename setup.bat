@echo off
REM Windows Setup Script for IDS System

echo ==================================================
echo IDS System - Installation and Setup (Windows)
echo ==================================================
echo.

REM Create virtual environment
echo [1/5] Setting up Backend Environment...
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
echo [2/5] Installing Backend Dependencies...
pip install --upgrade pip
pip install -r requirements.txt

REM Create directories
if not exist "backend\ml" mkdir backend\ml
if not exist "logs" mkdir logs

echo ✓ Backend setup complete
echo.

REM Frontend setup
echo [3/5] Setting up Frontend Environment...
cd frontend
call npm install
cd ..

echo ✓ Frontend setup complete
echo.

REM Database initialization
echo [4/5] Initializing Database...
python -c "from backend.app import create_app; app = create_app('development'); print('✓ Database initialized')"

echo.
echo [5/5] Creating Configuration Files...

REM Create .env file
(
    echo # Flask Configuration
    echo FLASK_ENV=development
    echo FLASK_APP=backend.app
    echo SECRET_KEY=dev-secret-key-change-in-production
    echo JWT_SECRET_KEY=jwt-secret-key-change-in-production
    echo # Database
    echo DATABASE_URL=sqlite:///ids_system.db
    echo # Encryption
    echo ENCRYPTION_KEY=change-this-to-32-char-key!!!!!!
    echo # Model
    echo MODEL_PATH=backend/ml/trained_model.pkl
    echo FEATURE_COLUMNS=backend/ml/feature_columns.json
    echo # Security
    echo CONFIDENCE_THRESHOLD=0.6
) > .env

echo.
echo ==================================================
echo ✓ Installation Complete!
echo ==================================================
echo.
echo Next Steps:
echo 1. Activate virtual environment:
echo    venv\Scripts\activate.bat
echo.
echo 2. Start the backend server:
echo    python -m flask run
echo.
echo 3. In another terminal, start the frontend:
echo    cd frontend
echo    npm run dev
echo.
echo 4. Open your browser and navigate to:
echo    http://localhost:5173
echo.
echo 5. Login with demo credentials:
echo    Username: admin
echo    Password: admin@123
echo.
echo Configuration:
echo - Backend API: http://localhost:5000
echo - Frontend: http://localhost:5173
echo - Database: SQLite (ids_system.db)
echo.
pause
