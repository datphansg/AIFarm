# AI Farm Management System - Project Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Setup Guide](#setup-guide)
5. [API Documentation](#api-documentation)
6. [Module Documentation](#module-documentation)
7. [Deployment](#deployment)
8. [Troubleshooting](#troubleshooting)

---

## Project Overview

**AI Farm Management System** is a comprehensive intelligent farm monitoring and management platform designed for poultry (chicken) farms. The system leverages AI and machine learning to:

- 🎥 **Real-time Video Monitoring**: YOLO-based object detection for automated farm monitoring
- 📊 **Sensor Data Management**: Collect and analyze environmental parameters (temperature, humidity, water/feed levels)
- 🤖 **AI Decision Making**: Risk evaluation and automated recommendations
- 🔔 **Alert System**: Real-time notifications via Telegram for critical conditions
- 💬 **GPT Analysis**: Advanced farm analysis using OpenAI's GPT models

**Key Features:**
- Multi-farm management support
- Real-time sensor data collection
- Automated risk assessment
- Telegram notifications
- RESTful API for integration
- Modern web dashboard (Next.js)
- Docker containerization
- Test coverage

---

## Architecture

### System Diagram
```
┌─────────────────────────────────────────────────────────┐
│                   AI Farm System                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Camera Stream ──→ [AI Camera Module]                   │
│                   (YOLO Detection)                      │
│                          ↓                              │
│  Sensors ──────→ [Backend API]                          │
│  (Temp/Humidity)        ↓                               │
│                   [PostgreSQL]                          │
│                        ↓                                │
│              [AI Services]                              │
│         ├─ Risk Evaluation                              │
│         ├─ Alert Service                                │
│         └─ GPT Analysis                                 │
│                        ↓                                │
│         [Telegram Bot] & [Dashboard]                    │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### Technology Stack
| Component | Technology | Version |
|-----------|-----------|---------|
| Backend | FastAPI | 0.136+ |
| Database | PostgreSQL | 16 |
| ORM | SQLAlchemy | 2.0+ |
| AI Vision | YOLOv8 | Latest |
| AI Analysis | OpenAI API | GPT-4 |
| Frontend | Next.js + React | 14+ |
| Containerization | Docker | Latest |
| Python | Python | 3.10+ |

---

## Project Structure

```
AIFarm/
├── backend/                    # FastAPI Backend
│   ├── main.py                # Application entry point
│   ├── database.py            # Database configuration
│   ├── conftest.py            # Pytest configuration
│   ├── models/
│   │   ├── farm.py            # Farm data model
│   │   └── sensor.py          # Sensor log data model
│   ├── routes/
│   │   ├── farm_routes.py     # Farm management endpoints
│   │   └── sensor_routes.py   # Sensor data endpoints
│   ├── services/
│   │   ├── alert_service.py   # Alert checking logic
│   │   └── gpt_agent.py       # GPT integration
│   ├── test_*.py              # Unit tests
│   └── requirements.txt        # Python dependencies
│
├── ai-camera/                  # Vision AI Module
│   ├── detect.py              # YOLO detection pipeline
│   └── requirements.txt
│
├── services/                   # Shared Services
│   ├── ai_decision.py         # Risk evaluation engine
│   └── requirements.txt
│
├── telegram-bot/               # Telegram Bot Integration
│   ├── bot.py                 # Telegram bot handler
│   └── requirements.txt
│
├── frontend/                   # Next.js Dashboard
│   ├── app/
│   │   └── page.tsx           # Main dashboard page
│   ├── package.json
│   └── next.config.js
│
├── docker-compose.yml          # Container orchestration
├── .env.example               # Environment variables template
├── README.md                  # Project README
└── DOCUMENTATION/             # Additional documentation
    ├── SETUP_GUIDE.md
    ├── API_REFERENCE.md
    └── DEPLOYMENT.md
```

---

## Setup Guide

### Prerequisites
- Docker & Docker Compose (for containerized setup)
- Python 3.10+ (for local development)
- PostgreSQL 16 (if not using Docker)
- Node.js 18+ (for frontend)
- API Keys:
  - OpenAI API Key
  - Telegram Bot Token

### 1. Environment Configuration

Create `.env` file in project root:

```env
# Backend
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_NAME=farm_ai
DEBUG=True

# OpenAI
OPENAI_API_KEY=sk-your-openai-key

# Telegram
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id

# Camera (Optional)
RTSP_URL=rtsp://camera-ip:554/stream

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 2. Docker Setup (Recommended)

```bash
# Clone repository
git clone <repository-url>
cd AIFarm

# Configure environment
cp .env.example .env
# Edit .env with your credentials

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 3. Local Development Setup

#### Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:password@localhost/farm_ai"
export OPENAI_API_KEY="your-key"

# Run migrations (if applicable)
# python -m alembic upgrade head

# Start server
uvicorn main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend

npm install
npm run dev  # http://localhost:3000
```

#### AI Camera Module
```bash
cd ai-camera

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
python detect.py
```

---

## API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication
Current version uses no authentication. Future versions should implement JWT.

### Endpoints

#### Farms

[Detailed API docs continue...]

---

## Module Documentation

### Backend (FastAPI)
[Detailed backend docs...]

### AI Camera Module
[Detailed AI camera docs...]

### Services
[Detailed services docs...]

### Telegram Bot
[Detailed bot docs...]

---

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for production deployment guidelines.

---

## Troubleshooting

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for common issues and solutions.

---

## Version History
- v0.1.0 - Initial release with basic functionality

## License
Proprietary - All Rights Reserved

## Support
For issues and support, please contact the development team.
