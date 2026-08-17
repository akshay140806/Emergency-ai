
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import random, math
from datetime import datetime

from database import get_db, create_tables, Incident, Responder
from models import IncidentCreate, IncidentUpdate, IncidentOut, ResponderOut, LocationShare

app = FastAPI(title="Emergency Intelligence Fusion API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    create_tables()


# ── INCIDENTS ──────────────────────────────────────────────

@app.get("/incidents", response_model=List[IncidentOut])
def list_incidents(status: str = None, db: Session = Depends(get_db)):
    q = db.query(Incident)
    if status:
        q = q.filter(Incident.status == status)
    incidents = q.order_by(Incident.timestamp.desc()).all()
    return incidents


@app.get("/incidents/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return inc


@app.post("/incidents", response_model=IncidentOut, status_code=201)
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)):
    inc = Incident(**payload.model_dump())
    db.add(inc)
    db.commit()
    db.refresh(inc)
    # Auto-assign a responder
    responder = Responder(
        incident_id=inc.id,
        name=random.choice(["Rajesh Kumar", "Priya Devi", "Arjun Ravi", "Meena Selvi"]),
        vehicle=random.choice(["Ambulance A12", "Fire Truck F3", "Police Unit P7"]),
        plate=f"TN {random.randint(1,99):02d} AB {random.randint(1000,9999)}",
        distance_km=round(random.uniform(1.0, 5.0), 1),
        eta_min=random.randint(3, 12),
    )
    db.add(responder)
    db.commit()
    return inc


@app.patch("/incidents/{incident_id}", response_model=IncidentOut)
def update_incident(incident_id: int, payload: IncidentUpdate, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(inc, field, value)
    db.commit()
    db.refresh(inc)
    return inc


@app.delete("/incidents/{incident_id}")
def delete_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    db.delete(inc)
    db.commit()
    return {"detail": "Incident deleted"}


# ── RESPONDERS ─────────────────────────────────────────────

@app.get("/incidents/{incident_id}/responder", response_model=ResponderOut)
def get_responder(incident_id: int, db: Session = Depends(get_db)):
    r = db.query(Responder).filter(Responder.incident_id == incident_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="No responder assigned")
    return r


@app.post("/incidents/{incident_id}/responder/tick")
def tick_responder(incident_id: int, db: Session = Depends(get_db)):
    """Simulate responder moving closer — call every few seconds from frontend."""
    r = db.query(Responder).filter(Responder.incident_id == incident_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="No responder assigned")
    if r.status == "arrived":
        return {"status": "arrived", "distance_km": 0, "eta_min": 0}
    reduction = round(random.uniform(0.05, 0.2), 2)
    r.distance_km = max(0.0, round(r.distance_km - reduction, 1))
    r.eta_min     = max(0, math.ceil(r.distance_km / 0.38))
    if r.distance_km <= 0.1:
        r.status      = "arrived"
        r.distance_km = 0.0
        r.eta_min     = 0
    db.commit()
    db.refresh(r)
    return {"status": r.status, "distance_km": r.distance_km, "eta_min": r.eta_min}


# ── LOCATION SHARE ─────────────────────────────────────────

@app.post("/incidents/location/share")
def share_location(payload: LocationShare, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == payload.incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.latitude  = payload.latitude
    inc.longitude = payload.longitude
    if payload.address:
        inc.location = payload.address
    db.commit()
    return {"detail": "Location updated", "latitude": payload.latitude, "longitude": payload.longitude}


# ── CANCEL / DUPLICATE ─────────────────────────────────────

@app.post("/incidents/{incident_id}/cancel")
def cancel_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.status = "cancelled"
    db.commit()
    return {"detail": "Incident cancelled"}


@app.post("/incidents/{incident_id}/duplicate")
def report_duplicate(incident_id: int, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    inc.status = "duplicate"
    db.commit()
    return {"detail": "Marked as duplicate"}


# ── SUMMARY (for Streamlit dashboard) ─────────────────────

@app.get("/summary")
def summary(db: Session = Depends(get_db)):
    all_inc      = db.query(Incident).all()
    total        = len(all_inc)
    high         = sum(1 for i in all_inc if i.severity == "High")
    total_reports= sum(i.report_count for i in all_inc)
    total_affected=sum(i.affected_count for i in all_inc)
    return {
        "total_incidents":  total,
        "high_severity":    high,
        "total_reports":    total_reports,
        "total_affected":   total_affected,
        "by_category": {
            cat: sum(1 for i in all_inc if i.category == cat)
            for cat in ["Police","Medical","Fire","Accident"]
        }
    }
