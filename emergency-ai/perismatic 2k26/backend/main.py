from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from typing import Optional
import os, random, pathlib
import requests
import threading
import time
import json
from datetime import datetime
from uuid import uuid4

BASE_DIR = pathlib.Path(__file__).parent

def resolve_frontend_dir() -> pathlib.Path:
    # Prefer React build output, then vanilla frontend, then backend fallback static.
    candidates = [
        BASE_DIR.parent / "emergency-react" / "dist",
        BASE_DIR.parent / "frontend",
        BASE_DIR / "static",
    ]
    for candidate in candidates:
        if (candidate / "index.html").exists():
            return candidate
    return BASE_DIR / "static"

STATIC_DIR = resolve_frontend_dir()

app = FastAPI(title="GUARDIAN Emergency Response API")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

# ─── TWILIO CONFIG (environment) ──────────────────────────────────────────────
TWILIO_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM = os.getenv("TWILIO_PHONE_NUMBER", "")
ALERT_TO = os.getenv("ALERT_PHONE_NUMBER", "")
GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:5000")
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "mobile_events.jsonl"


def append_mobile_log(event_type: str, payload: dict) -> None:
    """Append structured mobile backend events for debugging and audit."""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": event_type,
            "payload": payload,
        }
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=True) + "\n")
    except Exception:
        # Logging must never block request flow.
        pass


class TextInput(BaseModel):
    text: str

class AlertRequest(BaseModel):
    message: str
    emergency_type: str
    priority: str
    alert_phone: str
    user_name: Optional[str] = "User"
    twilio_sid: Optional[str] = None
    twilio_token: Optional[str] = None
    twilio_from: Optional[str] = None

class TestTwilioRequest(BaseModel):
    twilio_sid: str
    twilio_token: str
    twilio_from: str
    alert_phone: str
    user_name: Optional[str] = "User"

class EmergencyResponse(BaseModel):
    emergency_type: str
    priority: str
    confidence: float
    location: str = "13.0827°N, 80.2707°E — Chennai, Tamil Nadu"

# ─── NLP Classification ───────────────────────────────────────────────────────
KEYWORDS = {
    "medical": {
        "tamil": ["மூச்சு","இதயம்","வலி","காயம்","ரத்தம்","மயக்கம்","விபத்து","நோய்","மருத்துவ"],
        "english": ["breath","heart","pain","injury","blood","unconscious","accident","medical","ambulance","chest","stroke","seizure","overdose","faint","hospital","doctor"]
    },
    "police": {
        "tamil": ["தாக்க","பின்தொடர","திருட","கொள்ளை","அச்சுறுத்தல்","ஆபத்து","கொலை","கடத்தல்"],
        "english": ["attack","follow","theft","robbery","threat","danger","police","assault","murder","kidnap","stalk","weapon","gun","knife","fight","violence","rape","harass"]
    },
    "fire": {
        "tamil": ["தீ","புகை","எரி","வெடி","தீப்பிடி"],
        "english": ["fire","smoke","burning","explosion","blast","flame","arson","wildfire","gas leak"]
    }
}

def classify(text: str) -> EmergencyResponse:
    t = text.lower()
    scores = {"medical": 0, "police": 0, "fire": 0}
    for cat, kw in KEYWORDS.items():
        for w in kw["tamil"] + kw["english"]:
            if w.lower() in t:
                scores[cat] += 1
    max_score = max(scores.values())
    if max_score == 0:
        return EmergencyResponse(emergency_type="General", priority="Medium", confidence=0.50)
    etype = max(scores, key=scores.get)
    confidence = min(0.97, 0.60 + max_score * 0.08)
    priority = "High" if max_score >= 2 or etype == "fire" else "Medium"
    return EmergencyResponse(emergency_type=etype.capitalize(), priority=priority, confidence=round(confidence, 2))

def send_sms(sid, token, from_, to, body):
    from twilio.rest import Client
    client = Client(sid, token)
    msg = client.messages.create(body=body, from_=from_, to=to)
    return msg.sid


def _build_gateway_payload(text: str, analysis: EmergencyResponse) -> dict:
    """Build normalized payload for integration gateway forwarding."""
    emergency_type = (analysis.emergency_type or "OTHER").upper()
    if emergency_type not in {"FIRE", "MEDICAL", "ACCIDENT", "CRIME", "POLICE", "DISTRESS", "TRAFFIC", "RESCUE", "OTHER"}:
        emergency_type = "OTHER"

    severity_map = {
        "High": 80,
        "Medium": 55,
        "Low": 30,
    }
    severity_score = severity_map.get(analysis.priority, 50)

    return {
        "type": "text",
        "text": text,
        "incident_type": emergency_type,
        "location": analysis.location,
        "user_id": "mobile_app_user",
        "user_name": "Mobile App User",
        "language": "english",
        "severity_score": severity_score,
    }


def _submit_to_gateway_worker(payload: dict, request_id: str) -> None:
    """Background gateway forwarding to avoid blocking mobile response latency."""
    try:
        response = requests.post(f"{GATEWAY_URL}/api/user/report", json=payload, timeout=1.2)
        append_mobile_log("gateway_forward", {
            "request_id": request_id,
            "status_code": response.status_code,
            "incident_type": payload.get("incident_type"),
            "location": payload.get("location"),
        })
    except Exception as exc:
        # Do not fail mobile response if gateway forwarding is temporarily unavailable.
        append_mobile_log("gateway_forward_failed", {
            "request_id": request_id,
            "error": str(exc),
            "incident_type": payload.get("incident_type"),
        })


def submit_to_gateway(text: str, analysis: EmergencyResponse, request_id: str) -> None:
    """Forward to integration gateway asynchronously for lower response latency."""
    payload = _build_gateway_payload(text, analysis)
    worker = threading.Thread(
        target=_submit_to_gateway_worker,
        args=(payload, request_id),
        daemon=True,
    )
    worker.start()

# ─── API Endpoints ────────────────────────────────────────────────────────────
@app.post("/analyze-text", response_model=EmergencyResponse)
async def analyze_text(data: TextInput):
    if not data.text.strip():
        raise HTTPException(400, "Text cannot be empty")
    request_id = str(uuid4())
    started_at = time.perf_counter()
    result = classify(data.text)
    submit_to_gateway(data.text, result, request_id)
    latency_ms = round((time.perf_counter() - started_at) * 1000, 2)
    append_mobile_log("analyze_text", {
        "request_id": request_id,
        "text_preview": data.text[:120],
        "emergency_type": result.emergency_type,
        "priority": result.priority,
        "confidence": result.confidence,
        "latency_ms": latency_ms,
    })
    return result

@app.post("/analyze-audio", response_model=EmergencyResponse)
async def analyze_audio(audio: UploadFile = File(...)):
    request_id = str(uuid4())
    started_at = time.perf_counter()
    audio_name = audio.filename or "unknown"
    audio_type = audio.content_type or "unknown"

    mock_texts = [
        "Someone is following me, I need police help",
        "மூச்சு விட முடியவில்லை உதவி வேண்டும்",
        "Fire in the building, smoke everywhere",
        "Heart attack, need ambulance immediately"
    ]
    sampled_text = random.choice(mock_texts)
    result = classify(sampled_text)
    submit_to_gateway(sampled_text, result, request_id)
    latency_ms = round((time.perf_counter() - started_at) * 1000, 2)
    append_mobile_log("analyze_audio", {
        "request_id": request_id,
        "audio_filename": audio_name,
        "audio_content_type": audio_type,
        "derived_text": sampled_text,
        "emergency_type": result.emergency_type,
        "priority": result.priority,
        "confidence": result.confidence,
        "latency_ms": latency_ms,
    })
    return result


@app.get("/api/logs/recent")
async def get_recent_mobile_logs(limit: int = 50):
    """Read recent mobile backend events for debugging voice latency and ingestion."""
    safe_limit = max(1, min(limit, 500))
    if not LOG_FILE.exists():
        return {"count": 0, "logs": []}

    try:
        lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
        selected = lines[-safe_limit:]
        parsed = []
        for line in selected:
            try:
                parsed.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return {"count": len(parsed), "logs": parsed}
    except Exception as exc:
        raise HTTPException(500, f"Unable to read logs: {exc}")

@app.post("/alert-contacts")
async def alert_contacts(req: AlertRequest):
    sid = req.twilio_sid or TWILIO_SID
    token = req.twilio_token or TWILIO_TOKEN
    from_ = req.twilio_from or TWILIO_FROM
    to = req.alert_phone or ALERT_TO

    if not sid or not token or not from_ or not to:
        raise HTTPException(400, "Twilio credentials or destination number not configured")

    body = (
        f"🚨 GUARDIAN EMERGENCY ALERT\n"
        f"{req.user_name} is in DANGER!\n"
        f"Type: {req.emergency_type} | Priority: {req.priority}\n"
        f"Message: {req.message[:100]}\n"
        f"Location: 13.0827°N, 80.2707°E\n"
        f"Call them immediately or contact emergency services!"
    )
    try:
        msg_sid = send_sms(sid, token, from_, to, body)
        return {"status": "ok", "sid": msg_sid}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@app.post("/test-twilio")
async def test_twilio(req: TestTwilioRequest):
    if not req.twilio_sid or not req.twilio_token or not req.twilio_from or not req.alert_phone:
        raise HTTPException(400, "Twilio test configuration is incomplete")

    body = (
        f"✅ GUARDIAN TEST MESSAGE\n"
        f"Hello {req.user_name}! Your Twilio alert is working correctly.\n"
        f"You will receive SOS alerts on this number."
    )
    try:
        msg_sid = send_sms(req.twilio_sid, req.twilio_token, req.twilio_from, req.alert_phone, body)
        return {"status": "ok", "sid": msg_sid}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@app.get("/api/health")
async def health():
    return {"app": "GUARDIAN", "status": "running", "version": "1.0.0"}


@app.get("/track/{incident_id}", response_class=HTMLResponse)
async def track_incident(incident_id: str):
        """Serve the original user tracking dashboard design with live incident binding."""
        try:
                template_path = BASE_DIR.parent.parent / "alertoweb" / "emergency_tracking.html"
                if not template_path.exists():
                        template_path = BASE_DIR.parent.parent.parent / "alertoweb" / "emergency_tracking.html"

                if not template_path.exists():
                        return HTMLResponse("<h2>Tracking template not found</h2>", status_code=500)

                html = template_path.read_text(encoding="utf-8")

                # Bind route-based ID directly so page always loads the requested tracking id.
                html = html.replace(
                        "const incidentId = urlParams.get('id') || urlParams.get('incident_id') || uuidv4();",
                        f"const incidentId = '{incident_id}';"
                )

                # Legacy template references API variable; bind it to gateway URL for compatibility.
                html = html.replace(
                        "const LOCAL_API   = 'http://127.0.0.1:8000';",
                        "const LOCAL_API   = 'http://127.0.0.1:8000';\nconst API = GATEWAY_API;"
                )

                return HTMLResponse(content=html, status_code=200)
        except Exception as exc:
                return HTMLResponse(
                        content=f"<html><body style='font-family:Arial;padding:20px'><h2>Tracking Error</h2><p>{str(exc)}</p></body></html>",
                        status_code=502,
                )

# ─── Serve React Frontend ─────────────────────────────────────────────────────
if STATIC_DIR.exists():
    # Mount frontend at root so one server/one port serves the full app.
    app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    print("\n🚨 GUARDIAN Emergency Response System")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("   App:  http://localhost:8000")
    print("   API:  http://localhost:8000/api/health")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
