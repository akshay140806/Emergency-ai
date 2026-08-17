"""
Request/Response Validation Models using Pydantic
Provides type-safe request validation and automatic OpenAPI documentation
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class LocationModel(BaseModel):
    """Location data model"""
    latitude: Optional[float] = Field(None, description="Latitude coordinate")
    longitude: Optional[float] = Field(None, description="Longitude coordinate")
    address: Optional[str] = Field(None, description="Human-readable address")
    area: Optional[str] = Field(None, description="Area or district name")


class ResponderModel(BaseModel):
    """Responder information model"""
    responder_id: str = Field(..., description="Unique responder identifier")
    responder_type: str = Field(..., description="Type: ambulance, fire, or police")
    name: str = Field(..., description="Responder name")
    location: Optional[LocationModel] = Field(None, description="Current location")
    status: Optional[str] = Field("AVAILABLE", description="Current status")
    
    @validator('responder_type')
    def validate_responder_type(cls, v):
        valid_types = ["ambulance", "fire", "police"]
        if v not in valid_types:
            raise ValueError(f"responder_type must be one of {valid_types}")
        return v


class EmergencyReport(BaseModel):
    """Emergency report model - validates emergency reports from any source"""
    
    text: Optional[str] = Field(None, description="Text description of emergency")
    incident_type: str = Field(..., description="Type of emergency")
    severity_score: Optional[int] = Field(50, ge=0, le=100, description="Severity 0-100")
    confidence: Optional[float] = Field(0.5, ge=0, le=1, description="Model confidence 0-1")
    location: Optional[LocationModel] = Field(None, description="Emergency location")
    reporter_phone: Optional[str] = Field(None, description="Reporter phone number")
    reporter_name: Optional[str] = Field(None, description="Reporter name")
    language: Optional[str] = Field("english", description="Language of report")
    source: Optional[str] = Field("unknown", description="Source: text, voice, image")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Fire at apartment building",
                "incident_type": "FIRE",
                "severity_score": 95,
                "location": {
                    "latitude": 13.0827,
                    "longitude": 80.2707,
                    "address": "Anna Nagar, Chennai"
                },
                "reporter_phone": "+91-9876543210",
                "language": "english",
                "source": "text"
            }
        }
    
    @validator('incident_type')
    def validate_incident_type(cls, v):
        valid_types = ["MEDICAL", "FIRE", "ACCIDENT", "CRIME", "POLICE", 
                      "DISTRESS", "TRAFFIC", "RESCUE", "OTHER", "UNKNOWN"]
        if v not in valid_types:
            raise ValueError(f"incident_type must be one of {valid_types}")
        return v
    
    @validator('language')
    def validate_language(cls, v):
        valid_langs = ["english", "tamil", "tanglish"]
        if v not in valid_langs:
            raise ValueError(f"language must be one of {valid_langs}")
        return v


class IncidentModel(BaseModel):
    """Incident model - complete incident data"""
    
    incident_id: str = Field(..., description="Unique incident identifier")
    timestamp: datetime = Field(..., description="When incident was created")
    location: LocationModel = Field(..., description="Incident location")
    incident_type: str = Field(..., description="Type of incident")
    severity_score: int = Field(..., ge=0, le=100, description="Severity 0-100")
    confidence: float = Field(..., ge=0, le=1, description="Classification confidence")
    status: str = Field("PENDING", description="Current incident status")
    assigned_responders: List[str] = Field(default_factory=list, description="Assigned responder IDs")
    description: Optional[str] = Field(None, description="Additional description")
    reporter_phone: Optional[str] = Field(None, description="Reporter phone")
    reporter_name: Optional[str] = Field(None, description="Reporter name")
    media_attachments: List[str] = Field(default_factory=list, description="Media file URLs")
    
    class Config:
        json_schema_extra = {
            "example": {
                "incident_id": "INC-20240308-001",
                "timestamp": "2024-03-08T10:30:00Z",
                "incident_type": "FIRE",
                "severity_score": 95,
                "status": "IN_PROGRESS",
                "location": {
                    "latitude": 13.0827,
                    "longitude": 80.2707,
                    "address": "Anna Nagar, Chennai"
                }
            }
        }


class IncidentUpdateModel(BaseModel):
    """Model for incident status updates"""
    
    incident_id: str = Field(..., description="Incident ID to update")
    status: str = Field(..., description="New status")
    assigned_responders: Optional[List[str]] = Field(None, description="List of responder IDs")
    notes: Optional[str] = Field(None, description="Update notes")
    
    @validator('status')
    def validate_status(cls, v):
        valid_statuses = ["PENDING", "IN_PROGRESS", "RESOLVED", "CANCELLED"]
        if v not in valid_statuses:
            raise ValueError(f"status must be one of {valid_statuses}")
        return v


class DuplicateCheckRequest(BaseModel):
    """Model for duplicate incident check"""
    
    location: LocationModel = Field(..., description="Incident location")
    incident_type: str = Field(..., description="Incident type")
    time_window_seconds: Optional[int] = Field(300, description="Time window for comparison")


class DuplicateCheckResponse(BaseModel):
    """Response for duplicate check"""
    
    is_duplicate: bool = Field(..., description="Whether it's likely a duplicate")
    similar_incident_id: Optional[str] = Field(None, description="Similar incident ID if found")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence of match")


class HealthCheckResponse(BaseModel):
    """Health check response model"""
    
    status: str = Field(..., description="Overall status: healthy or degraded")
    timestamp: datetime = Field(..., description="Health check timestamp")
    components: Dict[str, str] = Field(..., description="Component status map")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-03-08T10:30:00Z",
                "components": {
                    "ml_backend": "connected",
                    "user_dashboard": "connected",
                    "admin_dashboard": "connected",
                    "mobile_app": "connected"
                }
            }
        }


class StatisticsResponse(BaseModel):
    """Statistics response model"""
    
    total: int = Field(..., description="Total incidents")
    pending: int = Field(..., description="Pending incidents")
    in_progress: int = Field(..., description="In-progress incidents")
    resolved: int = Field(..., description="Resolved incidents")
    average_severity: float = Field(..., description="Average severity score")


class IncidentsListResponse(BaseModel):
    """Response for incidents list endpoint"""
    
    incidents: List[IncidentModel] = Field(..., description="List of incidents")
    total_count: int = Field(..., description="Total count")
    statistics: Optional[StatisticsResponse] = Field(None, description="Aggregate statistics")


class ErrorResponse(BaseModel):
    """Standard error response model"""
    
    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid incident type",
                "error_code": "VALIDATION_ERROR",
                "details": {"field": "incident_type", "value": "INVALID"},
                "timestamp": "2024-03-08T10:30:00Z"
            }
        }


class MLClassificationRequest(BaseModel):
    """Request model for ML classification"""
    
    text: Optional[str] = Field(None, description="Text to classify")
    language: str = Field("english", description="Language")
    audio_base64: Optional[str] = Field(None, description="Base64 encoded audio")
    image_base64: Optional[str] = Field(None, description="Base64 encoded image")


class MLClassificationResponse(BaseModel):
    """Response model for ML classification"""
    
    incident_type: str = Field(..., description="Classified incident type")
    severity_score: int = Field(..., description="Predicted severity")
    confidence: float = Field(..., description="Classification confidence")
    description: str = Field(..., description="Generated description")
    language_detected: Optional[str] = Field(None, description="Detected language")


if __name__ == "__main__":
    # Example usage and schema generation
    print("EmergencyReport Schema:")
    print(EmergencyReport.model_json_schema())
    
    # Validate example
    example = EmergencyReport(
        text="Fire at apartment",
        incident_type="FIRE",
        severity_score=95,
        location=LocationModel(latitude=13.0827, longitude=80.2707, address="Chennai")
    )
    print("\nExample Report:")
    print(example.model_dump())
