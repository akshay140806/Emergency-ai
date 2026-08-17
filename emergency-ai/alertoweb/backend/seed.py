
"""Run once to populate the DB with mock incidents: python seed.py"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, create_tables, Incident, Responder
from datetime import datetime, timedelta
import random

INCIDENTS = [
    {"location":"Downtown Financial District, Block 4","category":"Fire",    "severity":"High",  "report_count":47,"affected_count":120,"sources":["Call","App","Image"]},
    {"location":"Westside Highway, Exit 12",           "category":"Accident","severity":"High",  "report_count":31,"affected_count":8,  "sources":["Call","Text"]},
    {"location":"Central Park North Entrance",         "category":"Medical", "severity":"High",  "report_count":22,"affected_count":3,  "sources":["App","Call"]},
    {"location":"Eastgate Shopping Mall, Level 2",     "category":"Police",  "severity":"Medium","report_count":18,"affected_count":45, "sources":["App","Text","Image"]},
    {"location":"Harbor Bridge, Southbound Lane",      "category":"Accident","severity":"Medium","report_count":14,"affected_count":6,  "sources":["Call","App"]},
    {"location":"Northside Residential, Oak Street",   "category":"Fire",    "severity":"Medium","report_count":9, "affected_count":15, "sources":["Call","Image"]},
    {"location":"University Campus, Building C",       "category":"Medical", "severity":"Low",   "report_count":5, "affected_count":1,  "sources":["App"]},
    {"location":"Riverside Market, Stall 7",           "category":"Police",  "severity":"Low",   "report_count":3, "affected_count":2,  "sources":["Text","App"]},
]

RESPONDERS = ["Rajesh Kumar","Priya Devi","Arjun Ravi","Meena Selvi","Karthik Raj"]
VEHICLES   = ["Ambulance A12","Ambulance B4","Fire Truck F3","Police Unit P7","Police Unit P2"]

def seed():
    create_tables()
    db = SessionLocal()
    if db.query(Incident).count() > 0:
        print("DB already seeded.")
        db.close()
        return
    for i, data in enumerate(INCIDENTS):
        ts  = datetime.utcnow() - timedelta(minutes=random.randint(5, 60))
        inc = Incident(**data, status="active", timestamp=ts)
        db.add(inc)
        db.flush()
        r = Responder(
            incident_id=inc.id,
            name=RESPONDERS[i % len(RESPONDERS)],
            vehicle=VEHICLES[i % len(VEHICLES)],
            plate=f"TN {random.randint(1,99):02d} AB {random.randint(1000,9999)}",
            distance_km=round(random.uniform(0.5, 5.0), 1),
            eta_min=random.randint(2, 12),
        )
        db.add(r)
    db.commit()
    db.close()
    print(f"✅ Seeded {len(INCIDENTS)} incidents with responders.")

if __name__ == "__main__":
    seed()
