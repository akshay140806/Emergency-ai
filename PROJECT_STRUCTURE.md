# Project Structure

```
Emergency-ai/
│
├── README.md                          # Main documentation
├── PROJECT_STRUCTURE.md               # This file
│
├── emergency-ai/                      # Core ML System
│   ├── EMERGENCY_AI.py                # Main ML engine
│   ├── conversation_engine.py         # Conversation handling
│   ├── translator.py                  # Language translation
│   ├── tanglish_generator.py          # Tanglish support
│   ├── requirements.txt               # Python dependencies
│   ├── START.bat                      # Quick start script
│   │
│   ├── training/                      # ML Training
│   │   ├── dataset*.csv               # Training datasets
│   │   ├── train*.py                  # Training scripts
│   │   └── generate*.py               # Dataset generators
│   │
│   ├── model*.pkl                     # Trained ML models
│   ├── vectorizer*.pkl                # TF-IDF vectorizers
│   ├── incidents.json                 # Incident data
│   ├── logs.csv                       # System logs
│   │
│   ├── perismatic 2k26/               # Mobile Application
│   │   ├── backend/                   # FastAPI Backend
│   │   │   ├── main.py                # Main server
│   │   │   ├── requirements.txt       # Backend dependencies
│   │   │   └── static/                # Built React app
│   │   │
│   │   ├── emergency-react/           # React Frontend
│   │   │   ├── src/
│   │   │   │   ├── components/        # React components
│   │   │   │   │   ├── HomeTab.jsx    # Home screen (multi-modal input)
│   │   │   │   │   ├── ContactsTab.jsx # Emergency contacts
│   │   │   │   │   ├── VoiceCall.jsx  # Voice AI call
│   │   │   │   │   ├── HistoryTab.jsx # Incident history
│   │   │   │   │   └── SettingsTab.jsx # Settings
│   │   │   │   ├── App.jsx            # Main app
│   │   │   │   └── main.jsx           # Entry point
│   │   │   ├── package.json           # NPM dependencies
│   │   │   └── vite.config.js         # Vite config
│   │   │
│   │   ├── gateway_proxy.py           # Mobile proxy server
│   │   └── run.py                     # Run all services
│   │
│   ├── Prism/                         # Admin Dashboard
│   │   ├── dashboard.html             # Main dashboard
│   │   ├── dashboard.js               # Dashboard logic
│   │   ├── dashboard.css              # Dashboard styles
│   │   └── gateway-integration.js     # Gateway integration
│   │
│   └── alertoweb/                     # Web Adapter
│       ├── app.py                     # Flask app
│       ├── emergency_tracking.html    # Tracking page
│       └── gateway_adapter.py         # Gateway adapter
│
└── integration-gateway/               # Integration Layer
    ├── gateway.py                     # Main gateway (port 5000)
    ├── ml_backend_api.py              # ML API wrapper (port 5001)
    ├── voice_ai_call_handler.py       # Voice AI (port 5008)
    ├── voice_call_handler.py          # Voice handler (port 5007)
    ├── demo_call_simulator.py         # Demo simulator (port 5006)
    ├── phone_integration.py           # Phone system (port 5002)
    ├── sms_handler.py                 # SMS handling
    ├── plivo_integration.py           # Plivo integration
    ├── requirements.txt               # Python dependencies
    ├── config.json                    # Configuration
    ├── START_ALL.bat                  # Start all services
    │
    ├── tests/                         # Test Scripts
    │   ├── test_ml_integration.py     # ML integration tests
    │   ├── test_image_analysis.py     # Image analysis tests
    │   ├── test_gemini_working.py     # Gemini API tests
    │   ├── test_mobile_ml_actions.py  # Mobile ML tests
    │   ├── test_phone_system.py       # Phone system tests
    │   └── test_voice_call.html       # Voice call test page
    │
    └── scripts/                       # Utility Scripts
        ├── check_twilio_balance.py    # Check Twilio balance
        └── diagnose_twilio.py         # Diagnose Twilio issues
```

## Key Components

### Core Services

1. **ML Backend** (port 5001)
   - Text classification
   - Image analysis with Gemini Vision
   - Multi-language support

2. **Integration Gateway** (port 5000)
   - Request routing
   - WebSocket real-time updates
   - Incident management

3. **Mobile App** (port 8002)
   - React frontend
   - Multi-modal input (text, voice, audio, image)
   - Voice AI call interface

4. **Voice AI Handler** (port 5008)
   - Speech-to-text processing
   - AI response generation
   - Text-to-speech output

### Supporting Services

- **Mobile Proxy** (port 8001): Proxies requests from mobile app
- **Web Adapter** (port 8000): Incident tracking web interface
- **Demo Simulator** (port 5006): Demo call simulator
- **Phone Integration** (port 5002): Phone system integration

## Data Flow

```
User Input (Text/Voice/Audio/Image)
    ↓
Mobile App (React)
    ↓
Mobile Proxy
    ↓
Integration Gateway
    ↓
ML Backend (Classification/Vision)
    ↓
Gateway (Incident Creation)
    ↓
Real-time Broadcast (WebSocket)
    ↓
Dashboards & Responders
```

## File Types

- `.py` - Python source files
- `.jsx` - React components
- `.css` - Stylesheets
- `.html` - HTML pages
- `.js` - JavaScript files
- `.json` - Configuration/data files
- `.pkl` - Trained ML models
- `.csv` - Training data/logs
- `.bat` - Windows batch scripts
- `.md` - Documentation
