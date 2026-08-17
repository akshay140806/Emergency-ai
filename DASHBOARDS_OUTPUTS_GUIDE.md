# Emergency AI System - Outputs, Dashboards & Simulators Location Guide

## 📊 Dashboards Available

### 1. **Prism Dashboard** (Primary Admin Dashboard)
📁 Location: `emergency-ai/Prism/`

**Files:**
- `dashboard.html` - Main admin dashboard
- `enhanced-dashboard.html` - Enhanced version
- `index.html` - Home page
- `dashboard.js` - Dashboard logic
- `gateway-integration.js` - API integration

**How to Access:**
```bash
# Option 1: Open directly in browser
file:///c:/Users/ASUS/Downloads/Emergency-ai/emergency-ai/Prism/dashboard.html

# Option 2: With local server
python -m http.server 8000 --directory "c:\Users\ASUS\Downloads\Emergency-ai\emergency-ai\Prism"
# Then visit: http://localhost:8000/dashboard.html
```

**Features:**
- ✅ Real-time incident tracking
- ✅ Map visualization
- ✅ Responder assignment
- ✅ Statistics & metrics
- ✅ Live WebSocket updates

---

### 2. **AlertoWeb Dashboard** (User Dashboard)
📁 Location: `emergency-ai/alertoweb/`

**Files:**
- `emergency_tracking.html` - User emergency tracker
- `app.py` - Flask backend
- `gateway_adapter.py` - Gateway integration

**How to Access:**
```bash
# Option 1: Start Flask app
cd emergency-ai/alertoweb
python app.py
# Then visit: http://localhost:5001

# Option 2: Open HTML directly (limited functionality)
file:///c:/Users/ASUS/Downloads/Emergency-ai/emergency-ai/alertoweb/emergency_tracking.html
```

**Features:**
- ✅ User emergency report submission
- ✅ Real-time tracking
- ✅ Incident history
- ✅ Status updates

---

### 3. **Presmatic Mobile Dashboard**
📁 Location: `emergency-ai/perismatic 2k26/`

**Structure:**
```
perismatic 2k26/
├── frontend/           - React frontend
├── backend/            - Backend API
├── emergency-react/    - React components
├── streamlit_app/      - Streamlit dashboard
├── gateway_proxy.py    - Gateway proxy
└── run.py              - Runner script
```

**How to Access:**

**Option A: Streamlit Dashboard**
```bash
cd emergency-ai/"perismatic 2k26"
streamlit run streamlit_app.py
# Visit: http://localhost:8501
```

**Option B: React Frontend**
```bash
cd emergency-ai/"perismatic 2k26"/frontend
npm install
npm start
# Visit: http://localhost:3000
```

**Features:**
- ✅ Mobile-responsive design
- ✅ Real-time incident map
- ✅ Streamlit analytics
- ✅ WebSocket updates

---

## 📞 Call Simulator

### 1. **Demo Call Simulator**
📁 Location: `integration-gateway/demo_call_simulator.py`

**How to Run:**
```bash
cd integration-gateway
python demo_call_simulator.py
```

**What It Does:**
- Simulates emergency calls
- Generates test incidents
- Submits to gateway (/api/user/report)
- Generates random emergency scenarios

**Output:**
```
Simulating emergency call...
Incident Type: FIRE
Severity: 95/100
Location: Main Street, Downtown
Reporting to gateway...
Response: 200 OK
Incident ID: xxxxx
```

---

### 2. **Voice Call Handler**
📁 Location: `integration-gateway/voice_ai_call_handler.py`

**How to Use:**
```bash
cd integration-gateway
python voice_ai_call_handler.py
```

**Features:**
- ✅ Process voice calls
- ✅ Transcribe audio
- ✅ Classify emergency
- ✅ Route to responders

---

### 3. **Phone Integration**
📁 Location: `integration-gateway/phone_integration.py`

**Simulates:**
- SMS handling
- Call routing
- Incident dispatch

---

## 📊 Output & Logs Locations

### 1. **Gateway Logs**
📁 Location: `integration-gateway/logs/`

**Files:**
```
gateway.log              - Main gateway activity
alerto_adapter.log       - AlertoWeb integration
ml_backend.log          - ML backend logs
mobile_proxy.log        - Mobile app proxy logs
```

**View Logs:**
```bash
# Follow in real-time
tail -f integration-gateway/logs/gateway.log

# On Windows (PowerShell)
Get-Content integration-gateway/logs/gateway.log -Tail 50 -Wait
```

---

### 2. **Incident Data**
📁 Location: `emergency-ai/`

**Files:**
```
incidents.json          - All incidents (JSON format)
realtime_incidents.json - Real-time incident stream
emergency_calls.csv     - Call history (CSV)
logs.csv                - System logs (CSV)
```

**View Incidents:**
```bash
# Convert JSON to human-readable
cat emergency-ai/incidents.json | python -m json.tool

# View CSV
cat emergency-ai/emergency_calls.csv

# Monitor in real-time
tail -f emergency-ai/realtime_incidents.json
```

---

### 3. **Database Files**
📁 Locations:

```
emergency-ai/alertoweb/emergency.db      - AlertoWeb database
emergency-ai/emergency_ai.db             - Main database (SQLite)
integration-gateway/emergency_ai.db      - Gateway database
```

---

## 🚀 How to View Everything (Complete Guide)

### Step 1: Start Gateway (Already Running)
```bash
# Already running on port 5000
http://localhost:5000
```

### Step 2: View Gateway Logs
```bash
# Terminal
cd integration-gateway
tail -f logs/gateway.log
```

### Step 3: View Prism Admin Dashboard
```bash
# Open in browser
file:///c:/Users/ASUS/Downloads/Emergency-ai/emergency-ai/Prism/dashboard.html

# OR with local server on port 8000
cd emergency-ai/Prism
python -m http.server 8000
# Visit: http://localhost:8000/dashboard.html
```

### Step 4: View AlertoWeb Dashboard
```bash
# Terminal 1: Start AlertoWeb
cd emergency-ai/alertoweb
python app.py
# Visit: http://localhost:5001

# Terminal 2: View logs
tail -f ../logs.csv
```

### Step 5: Run Call Simulator
```bash
# Terminal 3: Run simulator
cd integration-gateway
python demo_call_simulator.py
```

### Step 6: View Real-time Incidents
```bash
# Terminal 4: Monitor incidents
cd emergency-ai
tail -f realtime_incidents.json
```

---

## 📈 Metrics & System Status

### View Metrics
```bash
# Real-time metrics (Prometheus format)
curl http://localhost:5000/metrics | head -50

# System health
curl http://localhost:5000/health
```

### View System Status
```bash
# Python script status monitor
cd integration-gateway
python system_status.py

# OR view generated reports
cat SYSTEM_RUNNING.md
cat SYSTEM_OPERATIONAL.md
cat FINAL_VERIFICATION.md
```

---

## 🎯 Quick Access URLs

| Service | URL | Port | Type |
|---------|-----|------|------|
| Gateway API | http://localhost:5000 | 5000 | REST API |
| Gateway Health | http://localhost:5000/health | 5000 | GET |
| Metrics | http://localhost:5000/metrics | 5000 | Prometheus |
| AlertoWeb | http://localhost:5001 | 5001 | Flask Web |
| Prism Dashboard | file:///.../Prism/dashboard.html | 8000 | HTML |
| Streamlit | http://localhost:8501 | 8501 | Streamlit |
| React Frontend | http://localhost:3000 | 3000 | React |

---

## 📂 File Structure Summary

```
Emergency-ai/
├── integration-gateway/           # Main gateway (RUNNING)
│   ├── gateway.py                 # Gateway server
│   ├── gemini_adapter.py          # Gemini API
│   ├── demo_call_simulator.py     # Call simulator ← RUN THIS
│   ├── voice_ai_call_handler.py   # Voice handler
│   ├── system_status.py           # Status monitor
│   ├── logs/                      # All logs ← VIEW THESE
│   │   ├── gateway.log
│   │   ├── alerto_adapter.log
│   │   └── ml_backend.log
│   └── tests/                     # Test scripts
│
├── emergency-ai/
│   ├── Prism/                     # Admin Dashboard ← OPEN THIS
│   │   ├── dashboard.html
│   │   ├── enhanced-dashboard.html
│   │   └── index.html
│   ├── alertoweb/                 # User Dashboard ← RUN THIS
│   │   ├── app.py
│   │   ├── emergency_tracking.html
│   │   └── backend/
│   ├── perismatic 2k26/           # Mobile Dashboard
│   │   ├── frontend/
│   │   ├── backend/
│   │   ├── streamlit_app/
│   │   └── gateway_proxy.py
│   ├── incidents.json             # All incidents ← VIEW THIS
│   ├── realtime_incidents.json    # Real-time ← TAIL THIS
│   ├── emergency_calls.csv        # Call history
│   └── logs.csv                   # System logs
│
└── Documentation
    ├── QUICK_REFERENCE.md         # Quick guide
    ├── GEMINI_SETUP_COMPLETE.md   # Setup guide
    ├── SYSTEM_OPERATIONAL.md      # Current status
    └── SYSTEM_RUNNING.md          # Status details
```

---

## 🔄 Starting Everything (One by One)

### Terminal 1: Gateway (ALREADY RUNNING)
```bash
cd integration-gateway
# Already running - check if it's still there
python gateway.py
```

### Terminal 2: AlertoWeb Dashboard
```bash
cd emergency-ai/alertoweb
python app.py
# Visit: http://localhost:5001
```

### Terminal 3: Streamlit Dashboard
```bash
cd emergency-ai/"perismatic 2k26"
streamlit run streamlit_app/app.py
# Visit: http://localhost:8501
```

### Terminal 4: Call Simulator
```bash
cd integration-gateway
while True; do python demo_call_simulator.py; sleep 30; done
```

### Terminal 5: Logs Viewer
```bash
cd integration-gateway
tail -f logs/gateway.log
```

---

## 🎮 Test the System

### Submit Test Emergency
```bash
curl -X POST http://localhost:5000/api/user/report \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Fire at apartment building!",
    "incident_type": "FIRE",
    "severity_score": 95,
    "location": {"latitude": 13.0827, "longitude": 80.2707}
  }'
```

### See it in dashboards:
1. Watch gateway logs update
2. Check Prism dashboard for map update
3. See AlertoWeb receive notification
4. View incidents.json file

---

## 📱 Dashboard Features

### Prism Admin Dashboard
- Real-time incident map
- Responder assignment
- Status tracking
- Analytics & statistics
- WebSocket live updates

### AlertoWeb User Dashboard
- Submit emergencies
- Track status
- View recommendations
- Receive updates

### Streamlit Mobile
- Analytics
- Charts
- Data visualization
- Mobile responsive

---

## ✅ What to Check Right Now

1. **Is Gateway running?**
   ```bash
   curl http://localhost:5000/health
   ```

2. **View latest logs**
   ```bash
   cd integration-gateway
   tail -f logs/gateway.log
   ```

3. **Check incidents recorded**
   ```bash
   cd emergency-ai
   cat incidents.json | python -m json.tool | head -50
   ```

4. **Open Prism Dashboard**
   ```
   file:///c:/Users/ASUS/Downloads/Emergency-ai/emergency-ai/Prism/dashboard.html
   ```

5. **Run Call Simulator**
   ```bash
   cd integration-gateway
   python demo_call_simulator.py
   ```

---

## Summary

| Item | Location | Start Command | Access |
|------|----------|----------------|--------|
| **Gateway** | integration-gateway/ | Running on port 5000 | http://localhost:5000 |
| **Prism Dashboard** | emergency-ai/Prism/ | Open HTML file | file:///.../dashboard.html |
| **AlertoWeb Dashboard** | emergency-ai/alertoweb/ | `python app.py` | http://localhost:5001 |
| **Streamlit Dashboard** | emergency-ai/perismatic 2k26/ | `streamlit run` | http://localhost:8501 |
| **Call Simulator** | integration-gateway/ | `python demo_call_simulator.py` | Terminal output |
| **Logs** | integration-gateway/logs/ | `tail -f gateway.log` | Terminal |
| **Data** | emergency-ai/ | - | incidents.json, CSV files |

---

**Everything is available and ready to view!** 🎉
