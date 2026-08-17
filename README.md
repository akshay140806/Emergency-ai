# Emergency Response AI System

Multi-modal emergency response system with AI-powered classification, voice interaction, and image analysis.

## Features

- **Multi-Modal Input**: Text, Voice, Audio Recording, Image Capture
- **AI Classification**: ML-based emergency type detection (Fire, Medical, Police, Accident)
- **Voice AI Call**: Real-time conversation with AI assistant
- **Image Analysis**: Gemini Vision AI for emergency detection from photos
- **Multi-Language**: Tamil, English, and Tanglish support
- **Real-Time Dashboard**: Live incident tracking and responder coordination
- **Auto-Dispatch**: Automatic emergency service notification

## Quick Start

### 1. Start All Services

```bash
cd integration-gateway
START_ALL.bat
```

This starts:
- ML Backend (port 5001)
- Integration Gateway (port 5000)
- Mobile App (port 8002)
- Voice AI Call Handler (port 5008)
- Demo Call Simulator (port 5006)
- All supporting services

### 2. Access Applications

- **Mobile App**: http://localhost:8002
- **Admin Dashboard**: http://localhost:8000
- **Demo Simulator**: http://localhost:5006

## System Architecture

```
┌─────────────────┐
│   Mobile App    │ (React - Port 8002)
│  - Text Input   │
│  - Voice Input  │
│  - Audio Record │
│  - Image Capture│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Mobile Proxy    │ (Port 8001)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Gateway      │ (Port 5000)
│  - Routing      │
│  - WebSocket    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   ML Backend    │ (Port 5001)
│  - Text ML      │
│  - Vision AI    │
│  - Gemini API   │
└─────────────────┘
```

## API Endpoints

### ML Backend (Port 5001)
- `POST /api/classify` - Text classification
- `POST /api/vision/analyze` - Image analysis

### Gateway (Port 5000)
- `POST /api/user/report` - Submit emergency report
- `GET /api/user/incidents` - Get user incidents
- `GET /api/admin/incidents` - Get all incidents (admin)

### Voice AI (Port 5008)
- `POST /api/voice/call/start` - Start voice call
- `POST /api/voice/call/process` - Process voice input
- `POST /api/voice/call/end` - End voice call

## Configuration

### API Keys

Set environment variable or update in code:
```
GEMINI_API_KEY=your_key_here
```

Model: `gemini-2.5-flash` (text), `gemini-2.0-flash-exp` (vision)

## Development

### Install Dependencies

```bash
# ML Backend
cd emergency-ai
pip install -r requirements.txt

# Integration Gateway
cd integration-gateway
pip install -r requirements.txt

# Mobile App
cd "emergency-ai/perismatic 2k26/emergency-react"
npm install
```

### Build Mobile App

```bash
cd "emergency-ai/perismatic 2k26/emergency-react"
npm run build
xcopy /E /I /Y dist\* ..\backend\static\
```

## Testing

### Test ML Classification
```bash
cd integration-gateway/tests
python test_ml_integration.py
```

### Test Image Analysis
```bash
python test_image_analysis.py
```

### Test Voice AI
```bash
python test_gemini_working.py
```

## Project Structure

```
Emergency-ai/
├── emergency-ai/              # Core ML system
│   ├── EMERGENCY_AI.py        # Main ML engine
│   ├── training/              # ML training data
│   ├── model*.pkl             # Trained models
│   ├── perismatic 2k26/       # Mobile app
│   │   ├── backend/           # FastAPI backend
│   │   └── emergency-react/   # React frontend
│   └── Prism/                 # Admin dashboard
│
└── integration-gateway/       # Integration layer
    ├── gateway.py             # Main gateway
    ├── ml_backend_api.py      # ML API wrapper
    ├── voice_ai_call_handler.py
    ├── demo_call_simulator.py
    └── START_ALL.bat          # Start all services
```

## Technologies

- **Backend**: Python, Flask, FastAPI
- **Frontend**: React, Vite
- **ML**: scikit-learn, TF-IDF
- **AI**: Google Gemini (2.5 Flash, 2.0 Flash Exp)
- **Real-time**: WebSocket, Socket.IO

## License

MIT
