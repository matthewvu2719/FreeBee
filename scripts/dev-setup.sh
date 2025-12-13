#!/bin/bash

# Gator Time Development Setup Script

echo "🐊 Setting up Gator Time development environment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are available"

# Build and start services (using light version for faster setup)
echo "🔨 Building Docker images..."
docker-compose -f docker-compose.light.yml build

echo "🚀 Starting development services..."
docker-compose -f docker-compose.light.yml up -d

echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if backend is running
echo "🔍 Checking backend health..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is running at http://localhost:8000"
else
    echo "⚠️  Backend might still be starting up. Check logs with: docker-compose -f docker-compose.dev.yml logs backend"
fi

echo "📱 Frontend (Expo) is running at http://localhost:19000"

echo ""
echo "🎉 Development environment is ready!"
echo ""
echo "Useful commands:"
echo "  View logs:           docker-compose -f docker-compose.light.yml logs -f"
echo "  Stop services:       docker-compose -f docker-compose.light.yml down"
echo "  Run backend tests:   docker-compose -f docker-compose.light.yml run --rm backend-test"
echo "  Backend shell:       docker-compose -f docker-compose.light.yml exec backend bash"
echo "  Frontend shell:      docker-compose -f docker-compose.light.yml exec frontend sh"
echo ""
echo "For full AI features (PaddleOCR + ERNIE), use: docker-compose -f docker-compose.dev.yml up -d"