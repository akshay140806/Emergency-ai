
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

import os
_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emergency.db")
DATABASE_URL = f"sqlite:///{_DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Incident(Base):
    __tablename__ = "incidents"

    id             = Column(Integer, primary_key=True, index=True)
    location       = Column(String, nullable=False)
    category       = Column(String, nullable=False)    # Police / Medical / Fire / Accident
    severity       = Column(String, nullable=False)    # High / Medium / Low
    report_count   = Column(Integer, default=1)
    affected_count = Column(Integer, default=1)
    sources        = Column(JSON, default=list)         # ["Call","App","Text","Image"]
    status         = Column(String, default="active")   # active / resolved
    latitude       = Column(Float, nullable=True)
    longitude      = Column(Float, nullable=True)
    timestamp      = Column(DateTime, default=datetime.utcnow)


class Responder(Base):
    __tablename__ = "responders"

    id          = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, nullable=False)
    name        = Column(String, nullable=False)
    vehicle     = Column(String, nullable=False)
    plate       = Column(String, nullable=False)
    distance_km = Column(Float, default=2.3)
    eta_min     = Column(Integer, default=6)
    status      = Column(String, default="en_route")   # en_route / arrived
    latitude    = Column(Float, nullable=True)
    longitude   = Column(Float, nullable=True)


def create_tables():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
