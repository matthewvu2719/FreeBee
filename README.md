# Gator Time 🐊

An AI-powered scheduling application that creates a unified timetable by combining manual input and OCR-based extraction from various sources. The system automatically calculates free time slots, detects conflicts, suggests optimal placements for new events, and provides intelligent time-management recommendations.

## Architecture

- **Backend**: FastAPI (Python) with PaddleOCR and ERNIE AI integration
- **Frontend**: React Native with TypeScript for cross-platform mobile support
- **AI Services**: PaddleOCR for document processing, ERNIE for natural language understanding
- **Development**: Docker-based development environment

## Quick Start with Docker

### Prerequisites

- Docker Desktop installed and running
- Git

### Setup

1. **Clone and navigate to the project:**
   ```bash
   git clone <repository-url>
   cd gator-time
   ```

2. **Run the setup script:**
   
   **On Windows:**
   ```cmd
   scripts\dev-setup.bat
   ```
   
   **On macOS/Linux:**
   ```bash
   chmod +x scripts/dev-setup.sh
   ./scripts/dev-setup.sh
   ```

   This uses the lightweight version for faster startup. For full AI features, use:
   ```bash
   docker-compose -f docker-compose.dev.yml up -d
   ```

3. **Access the applications:**
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Frontend (Expo): http://localhost:19000

### Development Commands

```bash
# Start lightweight development environment (faster startup)
docker-compose -f docker-compose.light.yml up -d

# Start full development environment (with AI dependencies)
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.light.yml logs -f

# Run backend tests
docker-compose -f docker-compose.light.yml run --rm backend-test

# Stop services
docker-compose -f docker-compose.light.yml down

# Backend shell access
docker-compose -f docker-compose.light.yml exec backend bash

# Frontend shell access
docker-compose -f docker-compose.light.yml exec frontend sh
```

## Project Structure

```
gator-time/
├── backend/                 # FastAPI Python backend
│   ├── app/
│   │   ├── models/         # Pydantic data models
│   │   ├── routers/        # API route handlers
│   │   ├── services/       # Business logic services
│   │   └── main.py         # FastAPI application entry point
│   ├── tests/              # Backend tests (pytest + Hypothesis)
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile
├── frontend/               # React Native frontend
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── screens/        # Screen components
│   │   ├── services/       # API client and services
│   │   ├── store/          # Redux state management
│   │   └── types/          # TypeScript type definitions
│   ├── e2e/                # End-to-end tests (Detox)
│   ├── package.json        # Node.js dependencies
│   └── Dockerfile
├── scripts/                # Development scripts
├── docker-compose.yml      # Production Docker setup
├── docker-compose.dev.yml  # Development Docker setup
└── .kiro/specs/           # Feature specifications
```

## Docker Configurations

The project provides multiple Docker configurations for different development needs:

### 🚀 Light Development (`docker-compose.light.yml`)
- **Fastest startup** - No heavy AI dependencies
- **Mock services** for OCR and ERNIE functionality
- **Perfect for** initial development, UI work, and API testing
- **Use when** you want to quickly iterate on core features

### 🤖 Full Development (`docker-compose.dev.yml`)
- **Complete AI stack** - PaddleOCR and ERNIE integration
- **Real AI services** for production-like testing
- **Use when** testing OCR document processing or AI features
- **Slower startup** due to ML library installation

### 📦 Production (`docker-compose.yml`)
- **Optimized for deployment**
- **No development volumes** or debug settings
- **Use for** staging and production environments

## Features

### Core Functionality
- ✅ Manual timetable creation and management
- 🔄 OCR-based schedule import from images and PDFs
- 🤖 AI-powered duration suggestions using ERNIE
- 📅 Automatic free time calculation and conflict detection
- 🎯 Intelligent event placement recommendations
- 🔗 Shared availability links for collaborative scheduling
- 📊 Activity recommendations from external APIs

### Technical Features
- 🐳 Docker-based development environment
- 🧪 Property-based testing with Hypothesis (Python) and fast-check (TypeScript)
- 📱 Cross-platform mobile app with React Native
- 🔒 Secure data handling and encryption
- 🌐 RESTful API with comprehensive documentation
- 🔄 Real-time state management with Redux

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation powered by FastAPI's automatic OpenAPI generation.

## Testing

### Backend Tests
```bash
# Run all backend tests
docker-compose -f docker-compose.dev.yml run --rm backend-test

# Run specific test file
docker-compose -f docker-compose.dev.yml exec backend python -m pytest tests/test_models.py -v

# Run with coverage
docker-compose -f docker-compose.dev.yml exec backend python -m pytest --cov=app tests/
```

### Frontend Tests
```bash
# Run frontend tests
docker-compose -f docker-compose.dev.yml exec frontend npm test

# Run property-based tests
docker-compose -f docker-compose.dev.yml exec frontend npm run test -- --testNamePattern="property"
```

## Environment Configuration

### Backend Environment Variables
Create a `.env` file in the `backend/` directory:

```env
# ERNIE API Configuration
ERNIE_API_KEY=your_ernie_api_key_here
ERNIE_SECRET_KEY=your_ernie_secret_key_here

# Application Settings
DEBUG=True
LOG_LEVEL=INFO
```

### Frontend Configuration
The frontend automatically connects to the backend at `http://localhost:8000` when running in development mode.

## Contributing

1. Follow the spec-driven development process in `.kiro/specs/`
2. Write tests for new functionality (both unit and property-based tests)
3. Ensure Docker containers build and run successfully
4. Update documentation as needed

## License

[Add your license information here]