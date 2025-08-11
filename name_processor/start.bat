@echo off
echo ========================================
echo    Name Processor - Quick Start
echo ========================================
echo.

echo Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker not found. Please install Docker Desktop.
    pause
    exit /b 1
)

echo Checking Docker Compose...
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker Compose not found. Please install Docker Compose.
    pause
    exit /b 1
)

echo Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo WARNING: Ollama not running or not accessible.
    echo Please make sure Ollama is installed and running:
    echo 1. Install Ollama from https://ollama.ai
    echo 2. Run: ollama pull llama3.2
    echo 3. Run: ollama serve
    echo.
    echo Press any key to continue anyway...
    pause
)

echo.
echo Starting Name Processor...
echo.

echo Building and starting containers...
docker-compose up --build -d

echo.
echo Waiting for services to start...
timeout /t 10 /nobreak >nul

echo.
echo Checking service status...
docker-compose ps

echo.
echo ========================================
echo    Services are starting...
echo ========================================
echo.
echo Frontend: http://localhost
echo API: http://localhost:5000
echo Health: http://localhost:5000/health
echo.
echo Press Ctrl+C to stop services
echo.

docker-compose logs -f
