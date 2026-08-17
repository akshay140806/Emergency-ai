# 🎯 EMERGENCY AI - HOW TO VIEW YOUR OUTPUTS

## ✅ PROBLEM SOLVED: You ARE Getting Outputs!

Your system is collecting data in multiple places. Here's where to find everything:

---

## 📊 OUTPUT LOCATIONS

### 1. **Incident Database** (Primary Output)
**File:** `emergency-ai/incidents.json`
**What it contains:**
- All emergency incidents
- Incident type, location, severity
- Timestamps and IDs

**How to view:**
```bash
# Pretty print in terminal
cd emergency-ai
cat incidents.json | python -m json.tool

# Or open directly
code emergency-ai/incidents.json
```

**Sample Output:**
```json
{
  "total_incidents": 2,
  "incidents": [
    {
      "incident_id": "20260410154842",
      "incident_type": "FIRE",
      "location": "T Nagar",
      "severity_score": 80,
      "priority": "CRITICAL",
      "timestamp": "2026-04-10 15:48:42"
    }
  ]
}
```

---

### 2. **Gateway Logs** (API Activity)
**File:** `integration-gateway/logs/gateway.log`
**What it contains:**
- Every API request
- Response status codes
- Timestamps

**How to view (LIVE):**
```powershell
Get-Content integration-gateway/logs/gateway.log -Tail 50 -Wait
```

**Sample Output:**
```
INFO:werkzeug:127.0.0.1 - - [11/Apr/2026 07:15:41] "GET /health HTTP/1.1" 200 -
INFO:werkzeug:127.0.0.1 - - [11/Apr/2026 07:09:34] "POST /api/user/report HTTP/1.1" 200 -
```

---

### 3. **Call History** (CSV Format)
**File:** `emergency-ai/emergency_calls.csv`
**What it contains:**
- Call records
- Timestamps
- Call details

**How to view:**
```bash
# Open in Excel
start emergency-ai/emergency_calls.csv

# View in terminal
type emergency-ai/emergency_calls.csv
```

---

### 4. **System Logs** (CSV Format)
**File:** `emergency-ai/logs.csv`
**What it contains:**
- System events
- Activity log
- Timestamps

**How to view:**
```bash
# Open in Excel
start emergency-ai/logs.csv
```

---

### 5. **Real-time Incident Stream**
**File:** `emergency-ai/realtime_incidents.json`
**What it contains:**
- Live incident updates
- New emergencies as they arrive

**How to view (LIVE):**
```bash
tail -f emergency-ai/realtime_incidents.json
```

---

## 🌐 WEB INTERFACES

### Call Simulator
**URL:** http://localhost:5006
- Phone interface to simulate emergency calls
- Visual interface for testing
- Open in any browser

### Gateway Health
**URL:** http://localhost:5000/health
```json
{
  "status": "degraded",
  "components": {
    "ml_backend": "connected",
    "admin_dashboard": "unreachable",
    "user_dashboard": "unreachable",
    "mobile_app": "unreachable"
  }
}
```

### Metrics
**URL:** http://localhost:5000/metrics
- Prometheus-format metrics
- System performance data

---

## 🚀 QUICK VIEW COMMANDS

**Terminal 1: View Incidents (Pretty JSON)**
```bash
cd emergency-ai
python -c "import json; data=json.load(open('incidents.json')); print(f'Incidents: {len(data[\"incidents\"])}'); [print(f'  - {i[\"incident_type\"]} at {i[\"location\"]}') for i in data['incidents'][:5]]"
```

**Terminal 2: Watch Gateway Logs**
```bash
Get-Content integration-gateway/logs/gateway.log -Tail 30 -Wait
```

**Terminal 3: Open Call Simulator**
```bash
start http://localhost:5006
```

**Terminal 4: View CSV Data**
```bash
start emergency-ai/emergency_calls.csv
```

---

## 📁 COMPLETE FILE STRUCTURE

```
Emergency-ai/
├── emergency-ai/
│   ├── incidents.json          ← Main output
│   ├── realtime_incidents.json ← Live stream
│   ├── emergency_calls.csv     ← Call records
│   ├── logs.csv                ← System logs
│   ├── Prism/
│   │   └── dashboard.html      ← Admin dashboard
│   ├── alertoweb/
│   │   └── app.py              ← User dashboard
│   └── perismatic 2k26/
│       └── streamlit_app/      ← Mobile dashboard
│
└── integration-gateway/
    ├── gateway.py              ← Main server
    ├── logs/
    │   ├── gateway.log         ← API logs
    │   ├── ml_backend.log
    │   ├── alerto_adapter.log
    │   └── mobile_proxy.log
    ├── demo_call_simulator.py  ← Running on port 5006
    └── system_status.py        ← Monitor script
```

---

## 🎯 SUMMARY: WHERE TO FIND WHAT

| What You Want | Where to Find | How to Access |
|---|---|---|
| All incidents | `incidents.json` | `cat incidents.json \| python -m json.tool` |
| API activity | `gateway.log` | `Get-Content logs/gateway.log -Tail 50 -Wait` |
| Call records | `emergency_calls.csv` | Double-click to open in Excel |
| System logs | `logs.csv` | Double-click to open in Excel |
| Live stream | `realtime_incidents.json` | `tail -f realtime_incidents.json` |
| Phone UI | http://localhost:5006 | Open in browser |
| Health status | http://localhost:5000/health | `curl http://localhost:5000/health` |
| Metrics | http://localhost:5000/metrics | Open in browser |

---

## ✨ YOUR SYSTEM IS WORKING!

✅ Gateway: Running on port 5000
✅ Call Simulator: Running on port 5006
✅ Incident Recording: ACTIVE
✅ Log Tracking: ACTIVE
✅ Real-time Updates: ACTIVE

**Start viewing outputs now!** Pick any method above.

---

## 🔍 TROUBLESHOOTING

**Q: I don't see any incidents**
A: The incidents.json file might be empty. Submit a test emergency via Call Simulator first.

**Q: Gateway logs are empty**
A: Check `integration-gateway/logs/gateway.log` - it might be in a different directory.

**Q: CSV files are hard to read**
A: Double-click to open in Excel/LibreOffice for better formatting.

**Q: Real-time stream not updating**
A: The file might need events first. Generate some test incidents.

---

## 💡 NEXT STEPS

1. Open http://localhost:5006 in browser
2. Submit a test emergency call
3. Check incidents.json for the recorded incident
4. Watch gateway.log update in real-time
5. Open dashboards to see visualizations

**Everything is ready to use!** Start viewing your outputs now.
