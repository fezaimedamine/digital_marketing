@echo off
REM Script de démarrage rapide pour Windows
REM Usage: start.bat [api|worker|all]

echo ======================================
echo 🚀 WhatsApp AI Agent - Quick Start
echo ======================================
echo.

REM Vérifier l'environnement virtuel
if not exist "venv\" (
    echo ⚠️  Virtual environment not found!
    echo Creating virtual environment...
    python -m venv venv
    
    echo Installing dependencies...
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    echo ✅ Virtual environment found
    call venv\Scripts\activate.bat
)

echo.

REM Démarrer les services Docker
echo 📦 Starting Docker services...
docker-compose up -d

echo.
echo ⏳ Waiting for services to be ready...
timeout /t 5 /nobreak >nul

echo.

REM Vérifier le mode
set MODE=%1
if "%MODE%"=="" set MODE=all

if "%MODE%"=="api" (
    echo Mode: API only
    echo 🌐 Starting FastAPI server...
    python main.py
) else if "%MODE%"=="worker" (
    echo Mode: Worker only
    echo ⚙️  Starting RabbitMQ Worker...
    python worker.py
) else if "%MODE%"=="all" (
    echo Mode: API + Worker
    echo.
    echo =============================================
    echo 📋 Next Steps:
    echo =============================================
    echo.
    echo 1️⃣  Start API in this terminal:
    echo    python main.py
    echo.
    echo 2️⃣  Start Worker in another terminal:
    echo    python worker.py
    echo.
    echo 3️⃣  Test the API:
    echo    curl http://localhost:8000/health
    echo.
    echo =============================================
) else (
    echo ❌ Invalid mode: %MODE%
    echo Usage: start.bat [api^|worker^|all]
    exit /b 1
)
