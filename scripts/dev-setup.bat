@echo off
REM Gator Time Development Setup Script for Windows

echo 🐊 Setting up Gator Time development environment...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo ✅ Docker and Docker Compose are available

REM Build and start services (using light version for faster setup)
echo 🔨 Building Docker images...
docker-compose -f docker-compose.light.yml build

echo 🚀 Starting development services...
docker-compose -f docker-compose.light.yml up -d

echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check if backend is running
echo 🔍 Checking backend health...
curl -f http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Backend is running at http://localhost:8000
) else (
    echo ⚠️  Backend might still be starting up. Check logs with: docker-compose -f docker-compose.dev.yml logs backend
)

echo 📱 Frontend (Expo) is running at http://localhost:19000

echo.
echo 🎉 Development environment is ready!
echo.
echo Useful commands:
echo   View logs:           docker-compose -f docker-compose.light.yml logs -f
echo   Stop services:       docker-compose -f docker-compose.light.yml down
echo   Run backend tests:   docker-compose -f docker-compose.light.yml run --rm backend-test
echo   Backend shell:       docker-compose -f docker-compose.light.yml exec backend bash
echo   Frontend shell:      docker-compose -f docker-compose.light.yml exec frontend sh
echo.
echo For full AI features (PaddleOCR + ERNIE), use: docker-compose -f docker-compose.dev.yml up -d