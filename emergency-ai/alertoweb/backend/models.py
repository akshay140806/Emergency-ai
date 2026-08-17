
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class IncidentCreate(BaseModel):
    location: str
    category: str
    severity: str
    report_count: int = 1
    affected_count: int = 1
    sources: List[str] = []
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class IncidentUpdate(BaseModel):
    severity: Optional[str] = None
    report_count: Optional[int] = None
    affected_count: Optional[int] = None
    status: Optional[str] = None
    sources: Optional[List[str]] = None


class IncidentOut(BaseModel):
    id: int
    location: str
    category: str
    severity: str
    report_count: int
    affected_count: int
    sources: List[str]
    status: str
    latitude: Optional[float]
    longitude: Optional[float]
    timestamp: datetime

    class Config:
        from_attributes = True


class ResponderOut(BaseModel):
    id: int
    incident_id: int
    name: str
    vehicle: str
    plate: str
    distance_km: float
    eta_min: int
    status: str
    latitude: Optional[float]
    longitude: Optional[float]

    class Config:
        from_attributes = True


class LocationShare(BaseModel):
    incident_id: int
    latitude: float
    longitude: float
    address: Optional[str] = None
