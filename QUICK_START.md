# Quick Start Guide

## 🚀 Start the System (One Command)

```bash
cd integration-gateway
START_ALL.bat
```

This starts all services automatically.

## 📱 Access the Applications

| Application | URL | Description |
|------------|-----|-------------|
| Mobile App | http://localhost:8002 | Main user interface |
| Admin Dashboard | http://localhost:8000 | Incident tracking |
| Demo Simulator | http://localhost:5006 | Call simulator for demos |

## ✨ Key Features

### 1. Multi-Modal Emergency Reporting

**Text Input**
- Type emergency description
- Real-time ML classification
- Live prediction display

**Voice Input** 🎤
- Speech-to-text
- Supports Tamil/English/Tanglish
- Real-time transcription

**Audio Recording** 🔴
- Record audio message
- ML analysis of recording
- Emergency type detection

**Image Capture** 📷 NEW!
- Capture photo with camera
- AI vision analysis
- Detects emergency type, objects, hazards
- Counts affected people

### 2. Voice AI Call

Click "EMERGENCY CALL" button to:
- Speak with AI assistant
- Get real-time responses
- Multi-language support
- Automatic incident creation

### 3. Alert Numbers

Quick access to:
- Police (100)
- Ambulance (108)
- Fire Service (101)
- Disaster Management
- Women Helpline
- Child Helpline

All with AI voice call integration!

## 🧪 Testing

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

## 🔧 Configuration

### API Keys

Current working configuration:
- **Gemini API Key**: Set using `GEMINI_API_KEY` environment variable
- **Text Model**: `gemini-2.5-flash`
- **Vision Model**: `gemini-2.0-flash-exp`

To change, update in:
- `integration-gateway/ml_backend_api.py`
- `integration-gateway/voice_ai_call_handler.py`
- `integration-gateway/demo_call_simulator.py`

## 📊 System Status Check

All services should show:
```
✓ ML Backend (5001)
✓ Integration Gateway (5000)
✓ Mobile Proxy (8001)
✓ Web Adapter (8000)
✓ Mobile App (8002)
✓ Voice AI Call Handler (5008)
✓ Demo Call Simulator (5006)
✓ Voice Call Handler (5007)
✓ Phone Integration (5002)
```

## 🎯 Common Tasks

### Rebuild Mobile App
```bash
cd "emergency-ai/perismatic 2k26/emergency-react"
npm run build
xcopy /E /I /Y dist\* ..\backend\static\
```

### Restart Single Service
```bash
cd integration-gateway
# Stop with Ctrl+C, then:
python ml_backend_api.py        # ML Backend
python gateway.py                # Gateway
python voice_ai_call_handler.py  # Voice AI
```

### View Logs
Check terminal windows for real-time logs from each service.

## 🐛 Troubleshooting

### Services Not Starting
- Check if ports are already in use
- Ensure Python and Node.js are installed
- Verify all dependencies installed

### ML Classification Not Working
- Ensure ML Backend (5001) is running
- Check model files exist (model*.pkl)
- Verify vectorizer files exist

### Image Analysis Failing
- Check Gemini API key is valid
- Ensure internet connection
- Verify image format (JPEG/PNG)

### Voice AI Not Responding
- Check Voice AI Handler (5008) is running
- Verify Gemini API key
- Ensure microphone permissions granted

## 📚 Documentation

- `README.md` - Main documentation
- `PROJECT_STRUCTURE.md` - Detailed project structure
- `QUICK_START.md` - This file

## 🎓 For Hackathon Demo

1. Start all services: `START_ALL.bat`
2. Open mobile app: http://localhost:8002
3. Demo features:
   - Text input with live ML
   - Voice input
   - Audio recording
   - **Image capture** (show fire/accident photo)
   - Voice AI call
   - Alert numbers with AI

4. Show admin dashboard: http://localhost:8000
5. Show real-time incident creation
6. Highlight multi-language support

## 💡 Tips

- Use Chrome for best compatibility
- Allow microphone/camera permissions
- Prepare sample emergency images for demo
- Test all features before presentation
- Keep all terminal windows visible for demo

## 🎉 You're Ready!

Your emergency response system is now organized and ready to use!
