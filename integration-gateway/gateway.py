"""
UNIFIED INTEGRATION GATEWAY
Connects all emergency response system components without modifying source code
"""

from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import requests
import json
import uuid
from datetime import datetime
from threading import Thread
import queue
import logging
import os
import socket
from urllib.parse import urlparse
import time
from typing import Dict, Any, List, Optional, Tuple
from requests.exceptions import RequestException
import re

# Import Gemini Adapter
from gemini_adapter import GeminiAdapter

# ============================================================================
# CONFIGURATION
# ============================================================================

app = Flask(__name__)
allowed_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()]
cors_origins = "*" if "*" in allowed_origins else allowed_origins
CORS(app, origins=cors_origins)
socketio = SocketIO(app, cors_allowed_origins=cors_origins)

# Component endpoints (configure these based on your deployment)
ML_BACKEND_URL = "http://localhost:5001"  # emergency-ai ML backend
USER_DASHBOARD_URL = "http://localhost:3000"  # alerto web
ADMIN_DASHBOARD_URL = "http://localhost:3001"  # prism
MOBILE_APP_URL = "http://localhost:3002"  # presmatic 2K26
# ============================================================================
# ML CLASSIFICATION ADAPTER (Using Gemini API)
# ============================================================================

# Use Gemini API for all ML classification tasks
MLBackendAdapter = GeminiAdapter  # Alias for compatibility

# For health checks, we'll use Gemini availability
COMPONENT_HEALTH_ENDPOINTS = {
    "gemini_api": "https://generativelanguage.googleapis.com",  # Gemini endpoint
    "user_dashboard": USER_DASHBOARD_URL,
    "admin_dashboard": ADMIN_DASHBOARD_URL,
    "mobile_app": MOBILE_APP_URL
}

# Event queue for real-time updates
event_queue = queue.Queue()

# In-memory incident store (use database in production)
incidents = {}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _probe_component(url: str) -> str:
    """Fast dependency probe via TCP connect to avoid slow HTTP read timeouts."""
    try:
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port

        if not host:
            return "unreachable"

        if port is None:
            port = 443 if parsed.scheme == "https" else 80

        with socket.create_connection((host, port), timeout=0.3):
            return "connected"
    except Exception:
        return "unreachable"


def _request_with_retry(method: str, url: str, timeout: int, retries: int = 3, backoff: float = 0.25, **kwargs: Any) -> requests.Response:
    """Retry transient upstream failures before returning an error."""
    last_error: Optional[RequestException] = None
    for attempt in range(1, retries + 1):
        try:
            response = requests.request(method, url, timeout=timeout, **kwargs)
            if response.status_code >= 500:
                raise requests.exceptions.HTTPError(
                    f"Upstream server error: {response.status_code}",
                    response=response
                )
            return response
        except RequestException as exc:
            last_error = exc
            logger.warning(f"Upstream request failed ({method} {url}) attempt {attempt}/{retries}: {exc}")
            if attempt < retries:
                time.sleep(backoff * attempt)

    raise last_error

# ============================================================================
# DATA SCHEMA - Common structure for all components
# ============================================================================

def create_incident_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    """Create standardized incident schema with comprehensive user details"""
    return {
        "incident_id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "location": data.get("location", "Unknown"),
        "incident_type": data.get("incident_type", "UNKNOWN"),
        "affected_count": data.get("affected_count", 0),
        "severity_score": data.get("severity_score", 0),
        "confidence": data.get("confidence", 0.0),
        "status": "PENDING",
        "description": data.get("description", ""),
        "reporter_id": data.get("reporter_id", "anonymous"),
        "reporter_name": data.get("reporter_name", "Anonymous"),
        "reporter_phone": data.get("reporter_phone", "Not provided"),
        "language": data.get("language", "english"),
        "media_urls": data.get("media_urls", []),
        "recommended_actions": data.get("recommended_actions", []),
        "assigned_responders": [],
        "route_optimization": None
    }


def _fallback_classification(text: str, provided_type: str = "") -> Dict[str, Any]:
    """Best-effort local classification used when upstream ML is unavailable."""
    allowed_types = {"FIRE", "MEDICAL", "ACCIDENT", "CRIME", "POLICE", "DISTRESS", "TRAFFIC", "RESCUE", "OTHER"}
    provided = (provided_type or "").strip().upper()
    if provided in allowed_types:
        incident_type = provided
    else:
        t = (text or "").lower()
        if any(k in t for k in ["fire", "smoke", "burn", "flame"]):
            incident_type = "FIRE"
        elif any(k in t for k in ["medical", "ambulance", "heart", "injury", "blood", "faint"]):
            incident_type = "MEDICAL"
        elif any(k in t for k in ["accident", "collision", "crash"]):
            incident_type = "ACCIDENT"
        elif any(k in t for k in ["police", "attack", "threat", "danger", "follow"]):
            incident_type = "POLICE"
        elif any(k in t for k in ["rescue", "trapped"]):
            incident_type = "RESCUE"
        else:
            incident_type = "DISTRESS" if t else "OTHER"

    severity_by_type = {
        "FIRE": 80,
        "MEDICAL": 75,
        "ACCIDENT": 70,
        "CRIME": 70,
        "POLICE": 65,
        "DISTRESS": 60,
        "TRAFFIC": 45,
        "RESCUE": 70,
        "OTHER": 50,
    }

    return {
        "incident_type": incident_type,
        "severity": severity_by_type.get(incident_type, 50),
        "confidence": 0.45,
        "affected_count": 1,
        "recommended_actions": []
    }


def _fallback_extract_location(text: str) -> str:
    """Extract a best-effort location from free text when ML extraction is unavailable."""
    if not text:
        return ""

    source = text.strip()
    lowered = source.lower()

    known_places = [
        "anna nagar", "t nagar", "velachery", "adyar", "tambaram", "nungambakkam",
        "kodambakkam", "porur", "guindy", "chromepet", "ambattur", "egmore",
        "kilpauk", "mylapore", "triplicane", "sowcarpet", "ashok nagar", "thiruvanmiyur",
        "perungudi", "omr", "sholinganallur", "saidapet", "guindy", "avadi",
        "chennai", "coimbatore", "madurai", "salem", "trichy", "tirunelveli",
    ]

    for place in known_places:
        if place in lowered:
            # Preserve readable title case in stored value.
            return place.title()

    patterns = [
        r"\b(?:at|near|in|on)\s+([A-Za-z0-9\-\s]{3,80}?)(?:\b(?:road|rd|street|st|avenue|ave|junction|signal|bus stand|station|bridge|hospital)\b)?(?:[\.,;]|$)",
        r"\b([0-9]{1,4}\s+[A-Za-z0-9\-\s]{3,80}\b(?:road|rd|street|st|avenue|ave))\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, source, flags=re.IGNORECASE)
        if match:
            candidate = (match.group(1) or "").strip(" ,.;:-")
            if len(candidate) >= 3:
                return candidate.title()

    return ""


def _ensure_incident_location(incident: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure incident has a usable location value, deriving from description when possible."""
    current = (incident.get("location") or "").strip()
    if current and current.lower() not in {"unknown", "n/a", "na", "none", "null", "demo location", "demo"}:
        return incident

    guessed = _fallback_extract_location(incident.get("description", ""))
    if guessed:
        incident["location"] = guessed
    return incident


def _auto_assign_responders(incident: Dict[str, Any]) -> List[str]:
    """Assign default responder units based on incident type for immediate actioning."""
    inc_type = (incident.get("incident_type") or "").upper()
    mapping: Dict[str, List[str]] = {
        "MEDICAL": ["AMB-101"],
        "ACCIDENT": ["AMB-102"],
        "FIRE": ["FIRE-201"],
        "POLICE": ["POL-301"],
        "CRIME": ["POL-302"],
        "DISTRESS": ["POL-303"],
        "RESCUE": ["RES-401"],
    }
    return mapping.get(inc_type, ["RESP-001"])

# ============================================================================
# ML BACKEND ADAPTER
# ============================================================================



# ============================================================================
# API GATEWAY ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check() -> Response:
    """Health check endpoint"""
    component_statuses: Dict[str, str] = {
        name: _probe_component(url)
        for name, url in COMPONENT_HEALTH_ENDPOINTS.items()
    }
    overall_status: str = "healthy" if all(v == "connected" for v in component_statuses.values()) else "degraded"

    return jsonify({
        "status": overall_status,
        "timestamp": datetime.now().isoformat(),
        "components": component_statuses
    })

# ============================================================================
# USER DASHBOARD ENDPOINTS (alerto web)
# ============================================================================

@app.route('/api/user/report', methods=['POST'])
def submit_user_report():
    """
    User submits emergency report (text/voice/image)
    From: alerto web (user dashboard)
    """
    try:
        # Handle different content types
        if request.content_type and 'multipart/form-data' in request.content_type:
            # Form data with possible file upload
            input_type = request.form.get("type", "text")
            data = {
                "type": input_type,
                "text": request.form.get("text", ""),
                "location": request.form.get("location", "Unknown"),
                "user_id": request.form.get("user_id", "anonymous"),
                "language": request.form.get("language", "english")
            }
        else:
            # JSON data
            data = request.get_json(silent=True) or {}
            input_type = data.get("type", "text")
        
        # Process through ML backend
        if input_type == "text":
            ml_result = MLBackendAdapter.process_text_input(
                data.get("text"),
                data.get("language", "english")
            )
        elif input_type == "voice":
            # Handle voice data
            if 'audio' in request.files:
                audio_file = request.files['audio']
                ml_result = MLBackendAdapter.process_voice_input(audio_file)
            elif data.get("text"):
                ml_result = MLBackendAdapter.process_text_input(
                    data.get("text"),
                    data.get("language", "english")
                )
            else:
                return jsonify({"error": "Voice input requires audio file or text"}), 400
        elif input_type == "image":
            # Handle image data
            if 'image' in request.files:
                image_file = request.files['image']
                ml_result = MLBackendAdapter.process_image_input(image_file)
            elif data.get("image_base64"):
                # Handle base64 encoded image
                ml_result = MLBackendAdapter.process_image_base64(data.get("image_base64"))
            else:
                return jsonify({"error": "Image input requires image file or base64 payload"}), 400
        else:
            return jsonify({"error": "Invalid input type"}), 400
        
        # Handle ML errors gracefully with local fallback so incidents still flow to dashboards.
        if "error" in ml_result:
            logger.warning(f"ML unavailable, using fallback classification: {ml_result.get('error')}")
            ml_result = _fallback_classification(data.get("text", ""), data.get("incident_type", ""))

        # Resolve location from multiple sources, filtering demo/test placeholders.
        placeholder_locations = {
            "",
            "unknown",
            "demo location",
            "demo",
            "test location",
            "n/a",
            "na",
            "none",
            "null",
        }

        def _clean_location(value: Any) -> str:
            location_value = (value or "").strip()
            if not location_value or location_value.lower() in placeholder_locations:
                return ""
            return location_value

        resolved_location = (
            _clean_location(data.get("location"))
            or _clean_location(ml_result.get("location"))
            or _clean_location(ml_result.get("address"))
        )

        # Last fallback: explicit location extraction from user text.
        if not resolved_location and data.get("text"):
            location_result = MLBackendAdapter.extract_location(data.get("text", ""))
            resolved_location = _clean_location(location_result.get("address"))

        # Final fallback: local regex/keyword extraction from caller text.
        if not resolved_location and data.get("text"):
            resolved_location = _clean_location(_fallback_extract_location(data.get("text", "")))

        if not resolved_location:
            resolved_location = "Unknown"
        
        provided_incident_type = (data.get("incident_type") or "").strip().upper()
        allowed_types = {"FIRE", "MEDICAL", "ACCIDENT", "CRIME", "POLICE", "DISTRESS", "TRAFFIC", "RESCUE", "OTHER"}

        # Create incident with ML results and comprehensive user data
        incident = create_incident_schema({
            "location": resolved_location,
            "incident_type": provided_incident_type if provided_incident_type in allowed_types else ml_result.get("incident_type", "UNKNOWN"),
            "severity_score": ml_result.get("severity", 50),
            "confidence": ml_result.get("confidence", 0.0),
            "description": data.get("text", data.get("message", ml_result.get("description", ""))),
            "reporter_id": data.get("user_id", "anonymous"),
            "reporter_name": data.get("user_name", "Anonymous"),
            "reporter_phone": data.get("user_phone", data.get("phone", "Not provided")),
            "language": data.get("language", "english"),
            "affected_count": ml_result.get("affected_count", 1),
            "recommended_actions": ml_result.get("recommended_actions", [])
        })
        
        # Add image-specific data if available
        if input_type == "image":
            incident["vision_analysis"] = {
                "objects_detected": ml_result.get("objects_detected", []),
                "location_type": ml_result.get("location_type", "Unknown"),
                "immediate_dangers": ml_result.get("immediate_dangers", []),
                "requires_immediate_response": ml_result.get("requires_immediate_response", False)
            }
        
        # Check for duplicates
        dedup_result = MLBackendAdapter.deduplicate_incidents(incident)
        
        if dedup_result.get("is_duplicate"):
            return jsonify({
                "status": "duplicate",
                "message": "Similar incident already reported",
                "existing_incident_id": dedup_result.get("existing_id")
            })
        
        # Store incident
        if not incident.get("assigned_responders"):
            incident["assigned_responders"] = _auto_assign_responders(incident)

        if incident.get("assigned_responders") and incident.get("status") == "PENDING":
            incident["status"] = "IN_PROGRESS"

        incidents[incident["incident_id"]] = incident
        
        # Broadcast to all dashboards and mobile app
        broadcast_incident_update(incident, "NEW_INCIDENT")
        
        return jsonify({
            "status": "success",
            "incident_id": incident["incident_id"],
            "incident": incident
        })
    
    except Exception as e:
        logger.error(f"Error submitting report: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/user/incidents', methods=['GET'])
def get_user_incidents():
    """Get incidents for user dashboard"""
    user_id = request.args.get("user_id")
    
    if user_id:
        user_incidents = [
            inc for inc in incidents.values()
            if inc.get("reporter_id") == user_id
        ]
    else:
        user_incidents = list(incidents.values())
    
    return jsonify({
        "incidents": user_incidents,
        "count": len(user_incidents)
    })

# ============================================================================
# ADMIN DASHBOARD ENDPOINTS (prism)
# ============================================================================

@app.route('/api/admin/incidents', methods=['GET'])
def get_all_incidents():
    """
    Get all incidents with filters
    For: prism (admin dashboard)
    """
    status = request.args.get("status")
    incident_type = request.args.get("type")
    
    filtered_incidents = list(incidents.values())
    
    if status:
        filtered_incidents = [
            inc for inc in filtered_incidents
            if inc.get("status") == status
        ]
    
    if incident_type:
        filtered_incidents = [
            inc for inc in filtered_incidents
            if inc.get("incident_type") == incident_type
        ]

    filtered_incidents = [_ensure_incident_location(inc) for inc in filtered_incidents]
    
    return jsonify({
        "incidents": filtered_incidents,
        "count": len(filtered_incidents),
        "statistics": calculate_statistics(filtered_incidents)
    })

@app.route('/api/admin/incident/<incident_id>', methods=['GET'])
def get_incident_details(incident_id):
    """
    Get detailed information for a specific incident
    Includes: location, contact info, status, responders, route
    For: admin, user, and mobile dashboards
    """
    if incident_id not in incidents:
        return jsonify({"error": "Incident not found"}), 404
    
    incident = _ensure_incident_location(incidents[incident_id])
    return jsonify({
        "status": "success",
        "incident": incident,
        "location_details": {
            "address": incident.get("location", "Unknown"),
            "description": incident.get("description", ""),
            "reporter_phone": incident.get("reporter_phone", "Not provided"),
            "reporter_name": incident.get("reporter_name", "Anonymous")
        },
        "responders": incident.get("assigned_responders", []),
        "route": incident.get("route_optimization")
    })

@app.route('/api/admin/incident/<incident_id>', methods=['PUT'])
def update_incident_status(incident_id):
    """Admin updates incident status"""
    data = request.get_json(silent=True) or {}
    
    if incident_id not in incidents:
        return jsonify({"error": "Incident not found"}), 404
    
    # Update incident
    incidents[incident_id].update({
        "status": data.get("status", incidents[incident_id]["status"]),
        "assigned_responders": data.get("assigned_responders", [])
    })
    
    # Broadcast update
    broadcast_incident_update(incidents[incident_id], "INCIDENT_UPDATED")
    
    return jsonify({
        "status": "success",
        "incident": incidents[incident_id]
    })

@app.route('/api/admin/analytics', methods=['GET'])
def get_analytics():
    """Get system analytics for admin dashboard"""
    return jsonify({
        "total_incidents": len(incidents),
        "by_type": count_by_type(incidents.values()),
        "by_status": count_by_status(incidents.values()),
        "average_severity": calculate_average_severity(incidents.values()),
        "response_times": calculate_response_times(incidents.values())
    })

# ============================================================================
# MOBILE APP ENDPOINTS (presmatic 2K26)
# ============================================================================

@app.route('/api/mobile/responder/incidents', methods=['GET'])
def get_responder_incidents():
    """
    Get incidents assigned to responder
    For: presmatic 2K26 (mobile app)
    """
    responder_id = request.args.get("responder_id")
    responder_type = request.args.get("type")  # ambulance, police, fire
    
    # Filter incidents for this responder
    responder_incidents = [
        inc for inc in incidents.values()
        if responder_id in inc.get("assigned_responders", [])
        or (inc.get("status") == "PENDING" and matches_responder_type(inc, responder_type))
    ]
    
    # Sort by severity and proximity
    responder_incidents.sort(
        key=lambda x: x.get("severity_score", 0),
        reverse=True
    )
    
    return jsonify({
        "incidents": responder_incidents,
        "count": len(responder_incidents)
    })

@app.route('/api/mobile/responder/accept', methods=['POST'])
def accept_incident():
    """Responder accepts incident"""
    data = request.get_json(silent=True) or {}
    incident_id = data.get("incident_id")
    responder_id = data.get("responder_id")
    
    if incident_id not in incidents:
        return jsonify({"error": "Incident not found"}), 404
    
    # Assign responder
    if responder_id not in incidents[incident_id]["assigned_responders"]:
        incidents[incident_id]["assigned_responders"].append(responder_id)
    
    incidents[incident_id]["status"] = "IN_PROGRESS"
    
    # Get optimized route (integrate with traffic system)
    route = get_optimized_route(
        data.get("current_location"),
        incidents[incident_id]["location"]
    )
    
    incidents[incident_id]["route_optimization"] = route
    
    # Broadcast update
    broadcast_incident_update(incidents[incident_id], "RESPONDER_ASSIGNED")
    
    return jsonify({
        "status": "success",
        "incident": incidents[incident_id],
        "route": route
    })

@app.route('/api/mobile/responder/location', methods=['POST'])
def update_responder_location():
    """Update responder's real-time location"""
    data = request.get_json(silent=True) or {}
    responder_id = data.get("responder_id")
    location = data.get("location")
    
    # Broadcast location update to dashboards
    socketio.emit('responder_location_update', {
        "responder_id": responder_id,
        "location": location,
        "timestamp": datetime.now().isoformat()
    }, namespace='/admin')
    
    return jsonify({"status": "success"})

# ============================================================================
# REAL-TIME WEBSOCKET EVENTS
# ============================================================================

@socketio.on('connect', namespace='/user')
def user_connect():
    """User dashboard connected"""
    logger.info("User dashboard connected")
    emit('connection_status', {'status': 'connected'})

@socketio.on('connect', namespace='/admin')
def admin_connect():
    """Admin dashboard connected"""
    logger.info("Admin dashboard connected")
    emit('connection_status', {'status': 'connected'})

@socketio.on('connect', namespace='/mobile')
def mobile_connect():
    """Mobile app connected"""
    logger.info("Mobile app connected")
    emit('connection_status', {'status': 'connected'})

def broadcast_incident_update(incident: Dict[str, Any], event_type: str) -> None:
    """Broadcast incident update to all connected clients"""
    # To user dashboard
    socketio.emit('incident_update', {
        "type": event_type,
        "incident": incident
    }, namespace='/user')
    
    # To admin dashboard
    socketio.emit('incident_update', {
        "type": event_type,
        "incident": incident,
        "statistics": calculate_statistics(incidents.values())  # type: ignore
    }, namespace='/admin')
    
    # To mobile app (only relevant incidents)
    socketio.emit('incident_alert', {
        "type": event_type,
        "incident": incident
    }, namespace='/mobile')

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def calculate_statistics(incidents_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate statistics for admin dashboard"""
    if not incidents_list:
        return {}
    
    return {
        "total": len(incidents_list),
        "pending": sum(1 for i in incidents_list if i.get("status") == "PENDING"),
        "in_progress": sum(1 for i in incidents_list if i.get("status") == "IN_PROGRESS"),
        "resolved": sum(1 for i in incidents_list if i.get("status") == "RESOLVED"),
        "average_severity": sum(i.get("severity_score", 0) for i in incidents_list) / len(incidents_list)
    }

def count_by_type(incidents_list: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count incidents by type"""
    types: Dict[str, int] = {}
    for inc in incidents_list:
        inc_type = inc.get("incident_type", "UNKNOWN")
        types[inc_type] = types.get(inc_type, 0) + 1
    return types

def count_by_status(incidents_list: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count incidents by status"""
    statuses: Dict[str, int] = {}
    for inc in incidents_list:
        status = inc.get("status", "UNKNOWN")
        statuses[status] = statuses.get(status, 0) + 1
    return statuses

def calculate_average_severity(incidents_list: List[Dict[str, Any]]) -> float:
    """Calculate average severity"""
    if not incidents_list:
        return 0
    return sum(i.get("severity_score", 0) for i in incidents_list) / len(incidents_list)

def calculate_response_times(incidents_list: List[Dict[str, Any]]) -> Dict[str, int]:
    """Calculate response time statistics"""
    # Placeholder - implement based on your needs
    return {
        "average": 0,
        "min": 0,
        "max": 0
    }

def matches_responder_type(incident: Dict[str, Any], responder_type: str) -> bool:
    """Check if incident matches responder type"""
    type_mapping: Dict[str, List[str]] = {
        "ambulance": ["MEDICAL", "ACCIDENT"],
        "police": ["POLICE", "CRIME", "DISTRESS"],
        "fire": ["FIRE"]
    }
    return incident.get("incident_type") in type_mapping.get(responder_type, [])

def get_optimized_route(start_location: str, end_location: str) -> Dict[str, Any]:
    """Get optimized route with traffic clearance"""
    # Integrate with your traffic system
    # Placeholder implementation
    return {
        "start": start_location,
        "end": end_location,
        "distance": "5.2 km",
        "estimated_time": "8 minutes",
        "waypoints": [],
        "traffic_signals_cleared": []
    }

@app.route('/api/mobile/responder/incident/<incident_id>', methods=['GET'])
def get_mobile_incident_detail(incident_id):
    """
    Get incident details for mobile responder
    Includes location, reporter info, and required response details
    For: presmatic 2K26 (mobile app)
    """
    if incident_id not in incidents:
        return jsonify({"error": "Incident not found"}), 404
    
    incident = incidents[incident_id]
    return jsonify({
        "status": "success",
        "incident": incident,
        "location_details": {
            "address": incident.get("location", "Unknown"),
            "coordinates": {
                "latitude": 13.0827,  # Implement geocoding in production
                "longitude": 80.2707
            },
            "description": incident.get("description", "")
        },
        "reporter_details": {
            "name": incident.get("reporter_name", "Anonymous"),
            "phone": incident.get("reporter_phone", "Not provided"),
            "language": incident.get("language", "english")
        },
        "response_info": {
            "severity": incident.get("severity_score", 0),
            "estimated_responders": matches_responder_type(incident, "ambulance") and ["AMB"] or ["RESP"],
            "assigned_responders": incident.get("assigned_responders", [])
        }
    })

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*70)
    print("    UNIFIED INTEGRATION GATEWAY")
    print("="*70)
    print("Connecting all emergency response components...")
    print()
    print("Components:")
    print("  - ML Backend (emergency-ai)")
    print("  - User Dashboard (alerto web)")
    print("  - Admin Dashboard (prism)")
    print("  - Mobile App (presmatic 2K26)")
    print()
    print("Gateway running on: http://localhost:5000")
    print("="*70)
    
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    socketio.run(app, host='0.0.0.0', port=5000, debug=debug_mode)
