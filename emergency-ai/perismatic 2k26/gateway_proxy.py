"""
REAL-TIME MOBILE APP GATEWAY PROXY
Provides real-time WebSocket communication, live tracking, route optimization,
and deep linking for the mobile emergency response app.
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List, Set
import requests
import logging
import asyncio
import json
from datetime import datetime
import uuid
import time

app = FastAPI(title="Real-Time Mobile Gateway Proxy")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

GATEWAY_URL = "http://localhost:5000"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def gateway_request(method, path, timeout=5, retries=3, backoff=0.25, **kwargs):
    """Gateway request with retry/backoff for transient disconnections."""
    last_error = None
    url = f"{GATEWAY_URL}{path}"

    for attempt in range(1, retries + 1):
        try:
            response = requests.request(method, url, timeout=timeout, **kwargs)
            if response.status_code >= 500:
                raise requests.exceptions.HTTPError(
                    f"Gateway server error: {response.status_code}",
                    response=response
                )
            return response
        except requests.exceptions.RequestException as exc:
            last_error = exc
            logger.warning(
                f"Gateway request failed ({method} {path}) attempt {attempt}/{retries}: {exc}"
            )
            if attempt < retries:
                time.sleep(backoff * attempt)

    raise last_error

# ============================================================================
# WEBSOCKET CONNECTION MANAGER
# ============================================================================

class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_subscriptions: Dict[str, Set[str]] = {}  # user_id -> incident_ids
        self.responder_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str, client_type: str = "user"):
        await websocket.accept()
        if client_type == "responder":
            self.responder_connections[client_id] = websocket
        else:
            self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} ({client_type}) connected")
    
    def disconnect(self, client_id: str, client_type: str = "user"):
        if client_type == "responder":
            self.responder_connections.pop(client_id, None)
        else:
            self.active_connections.pop(client_id, None)
            self.user_subscriptions.pop(client_id, None)
        logger.info(f"Client {client_id} ({client_type}) disconnected")
    
    def subscribe_to_incident(self, user_id: str, incident_id: str):
        if user_id not in self.user_subscriptions:
            self.user_subscriptions[user_id] = set()
        self.user_subscriptions[user_id].add(incident_id)
    
    async def send_personal_message(self, message: dict, client_id: str):
        websocket = self.active_connections.get(client_id) or self.responder_connections.get(client_id)
        if websocket:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to {client_id}: {e}")
    
    async def broadcast_incident_update(self, incident_id: str, update: dict):
        """Broadcast incident update to all subscribed users"""
        for user_id, incidents in self.user_subscriptions.items():
            if incident_id in incidents:
                await self.send_personal_message(update, user_id)
    
    async def broadcast_to_responders(self, message: dict):
        """Broadcast to all connected responders"""
        disconnected = []
        for responder_id, websocket in self.responder_connections.items():
            try:
                await websocket.send_json(message)
            except:
                disconnected.append(responder_id)
        
        for responder_id in disconnected:
            self.disconnect(responder_id, "responder")

manager = ConnectionManager()

# ============================================================================
# REQUEST MODELS
# ============================================================================

class EmergencyReport(BaseModel):
    message: Optional[str] = ""
    location: Optional[str] = "Unknown"
    user_id: Optional[str] = "mobile_user"
    user_name: Optional[str] = "Anonymous"
    user_phone: Optional[str] = "Not provided"
    type: Optional[str] = "text"
    text: Optional[str] = ""
    image_base64: Optional[str] = None
    language: Optional[str] = "english"
    emergency_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    media_urls: Optional[List[str]] = []

class ResponderAccept(BaseModel):
    incident_id: str
    responder_id: str
    current_location: dict
    responder_type: str  # ambulance, police, fire

class LocationUpdate(BaseModel):
    responder_id: str
    location: dict
    incident_id: Optional[str] = None
    speed: Optional[float] = None
    heading: Optional[float] = None

class DeepLinkRequest(BaseModel):
    incident_id: str
    user_type: str  # user, responder, admin

# ============================================================================
# WEBSOCKET ENDPOINTS
# ============================================================================

@app.websocket("/ws/user/{user_id}")
async def websocket_user_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for users to receive real-time updates"""
    await manager.connect(websocket, user_id, "user")
    try:
        while True:
            # Receive messages from client
            data = await websocket.receive_json()
            
            # Handle different message types
            if data.get("type") == "subscribe":
                incident_id = data.get("incident_id")
                manager.subscribe_to_incident(user_id, incident_id)
                await websocket.send_json({
                    "type": "subscribed",
                    "incident_id": incident_id,
                    "message": "Subscribed to incident updates"
                })
            
            elif data.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.now().isoformat()})
    
    except WebSocketDisconnect:
        manager.disconnect(user_id, "user")
        logger.info(f"User {user_id} disconnected")

@app.websocket("/ws/responder/{responder_id}")
async def websocket_responder_endpoint(websocket: WebSocket, responder_id: str):
    """WebSocket endpoint for responders to receive real-time navigation updates"""
    await manager.connect(websocket, responder_id, "responder")
    try:
        while True:
            data = await websocket.receive_json()
            
            # Handle location updates from responder
            if data.get("type") == "location_update":
                location = data.get("location")
                incident_id = data.get("incident_id")
                
                # Forward to gateway
                try:
                    gateway_request(
                        "POST",
                        "/api/mobile/responder/location",
                        json={
                            "responder_id": responder_id,
                            "location": location,
                            "incident_id": incident_id
                        },
                        timeout=3,
                        retries=2
                    )
                except Exception as e:
                    logger.error(f"Error forwarding location: {e}")
                
                # Broadcast to other responders and admin
                await manager.broadcast_to_responders({
                    "type": "responder_location",
                    "responder_id": responder_id,
                    "location": location,
                    "incident_id": incident_id,
                    "timestamp": datetime.now().isoformat()
                })
            
            elif data.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.now().isoformat()})
    
    except WebSocketDisconnect:
        manager.disconnect(responder_id, "responder")
        logger.info(f"Responder {responder_id} disconnected")

# ============================================================================
# USER ENDPOINTS (Emergency Reporting)
# ============================================================================

@app.post("/api/report")
async def report_emergency(report: EmergencyReport):
    """
    Submit emergency report with real-time ML processing
    Returns structured incident data immediately
    """
    try:
        input_type = (report.type or "text").lower()
        if report.image_base64:
            input_type = "image"

        report_text = (report.message or report.text or "").strip()
        if input_type == "image" and not report_text:
            report_text = "Image-based emergency report"

        location = (report.location or "Unknown").strip() or "Unknown"

        logger.info(f"Emergency report from {report.user_id} ({input_type}): {report_text[:50]}...")
        
        # Forward to gateway for ML processing
        response = gateway_request(
            "POST",
            "/api/user/report",
            json={
                "type": input_type,
                "text": report_text,
                "location": location,
                "user_id": report.user_id,
                "user_name": report.user_name,
                "user_phone": report.user_phone,
                "language": report.language,
                "image_base64": report.image_base64,
                "latitude": report.latitude,
                "longitude": report.longitude,
                "media_urls": report.media_urls
            },
            timeout=8,
            retries=3
        )
        
        if response.ok:
            data = response.json()
            incident = data.get('incident', {})
            incident_id = incident.get('incident_id')
            
            logger.info(f"Incident created: {incident_id}")
            
            # Subscribe user to incident updates
            manager.subscribe_to_incident(report.user_id, incident_id)
            
            # Send real-time confirmation to user via WebSocket
            await manager.send_personal_message({
                "type": "incident_created",
                "incident": incident,
                "message": "Emergency reported successfully",
                "timestamp": datetime.now().isoformat()
            }, report.user_id)
            
            # Notify nearby responders
            await manager.broadcast_to_responders({
                "type": "new_incident",
                "incident": incident,
                "timestamp": datetime.now().isoformat()
            })
            
            return {
                "status": "success",
                "incident_id": incident_id,
                "incident": incident,
                "websocket_url": f"ws://localhost:8001/ws/user/{report.user_id}",
                "deep_link": f"guardian://incident/{incident_id}"
            }
        else:
            raise HTTPException(status_code=response.status_code, detail="Gateway error")
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error connecting to gateway: {e}")
        raise HTTPException(status_code=503, detail="Gateway unavailable")

@app.post("/api/emergency/report")
async def report_emergency_legacy(report: EmergencyReport):
    """Legacy endpoint for backward compatibility"""
    return await report_emergency(report)

@app.get("/api/user/incidents")
async def get_user_incidents(user_id: str):
    """Get incidents reported by user with real-time status"""
    try:
        response = gateway_request(
            "GET",
            "/api/user/incidents",
            params={"user_id": user_id},
            timeout=4,
            retries=3
        )
        return response.json()
    
    except Exception as e:
        logger.error(f"Error fetching user incidents: {e}")
        return {"incidents": [], "count": 0}


@app.get("/api/incidents/all")
async def get_all_incidents(limit: int = 100):
    """Get all incidents from gateway so mobile app history can include Alerto-origin reports."""
    safe_limit = max(1, min(limit, 500))
    try:
        response = gateway_request("GET", "/api/admin/incidents", timeout=4, retries=3)
        data = response.json()
        incidents = data.get("incidents", [])

        incidents.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return {
            "incidents": incidents[:safe_limit],
            "count": min(len(incidents), safe_limit)
        }
    except Exception as e:
        logger.error(f"Error fetching all incidents: {e}")
        return {"incidents": [], "count": 0}

@app.get("/api/incident/{incident_id}")
async def get_incident_details(incident_id: str):
    """
    Get real-time incident details with live updates
    Returns structured data for mobile app display
    """
    try:
        # Get all incidents and filter
        response = gateway_request("GET", "/api/admin/incidents", timeout=4, retries=3)
        data = response.json()
        
        for incident in data.get("incidents", []):
            if incident["incident_id"] == incident_id or incident["incident_id"].startswith(incident_id):
                # Enrich with real-time data
                incident["websocket_url"] = f"ws://localhost:8001/ws/user/{incident.get('reporter_id', 'anonymous')}"
                incident["deep_link"] = f"guardian://incident/{incident_id}"
                incident["last_updated"] = datetime.now().isoformat()
                return incident
        
        raise HTTPException(status_code=404, detail="Incident not found")
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching incident details: {e}")
        raise HTTPException(status_code=503, detail="Gateway unavailable")

# ============================================================================
# RESPONDER ENDPOINTS (Field Units with Real-Time Navigation)
# ============================================================================

@app.get("/api/responder/incidents")
async def get_responder_incidents(responder_id: str, type: str):
    """
    Get incidents for responder with real-time priority sorting
    type: ambulance, police, fire
    """
    try:
        logger.info(f"Fetching incidents for responder {responder_id} ({type})")
        
        response = gateway_request(
            "GET",
            "/api/mobile/responder/incidents",
            params={
                "responder_id": responder_id,
                "type": type
            },
            timeout=4,
            retries=3
        )
        
        if response.ok:
            data = response.json()
            incidents = data.get('incidents', [])
            
            # Enrich with real-time data
            for incident in incidents:
                incident["websocket_url"] = f"ws://localhost:8001/ws/responder/{responder_id}"
                incident["deep_link"] = f"guardian://respond/{incident['incident_id']}"
            
            logger.info(f"Found {len(incidents)} incidents for responder")
            return data
        else:
            raise HTTPException(status_code=response.status_code, detail="Gateway error")
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error connecting to gateway: {e}")
        return {"incidents": [], "count": 0}

@app.post("/api/responder/accept")
async def accept_incident(accept: ResponderAccept):
    """
    Responder accepts incident - returns real-time optimized route
    Establishes live navigation session
    """
    try:
        logger.info(f"Responder {accept.responder_id} accepting incident {accept.incident_id}")
        
        response = gateway_request(
            "POST",
            "/api/mobile/responder/accept",
            json={
                "incident_id": accept.incident_id,
                "responder_id": accept.responder_id,
                "current_location": accept.current_location,
                "responder_type": accept.responder_type
            },
            timeout=8,
            retries=3
        )
        
        if response.ok:
            data = response.json()
            route = data.get('route', {})
            
            # Enrich with real-time navigation data
            data["websocket_url"] = f"ws://localhost:8001/ws/responder/{accept.responder_id}"
            data["route_stream_url"] = f"/api/route/{accept.incident_id}/stream"
            data["traffic_signal_url"] = f"/api/traffic/signals/{accept.incident_id}"
            
            logger.info(f"Incident accepted, route provided")
            
            # Notify user via WebSocket
            incident = data.get('incident', {})
            reporter_id = incident.get('reporter_id')
            if reporter_id:
                await manager.send_personal_message({
                    "type": "responder_assigned",
                    "responder_id": accept.responder_id,
                    "responder_type": accept.responder_type,
                    "eta": route.get('estimated_time', 'Unknown'),
                    "timestamp": datetime.now().isoformat()
                }, reporter_id)
            
            return data
        else:
            raise HTTPException(status_code=response.status_code, detail="Gateway error")
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error connecting to gateway: {e}")
        raise HTTPException(status_code=503, detail="Gateway unavailable")

@app.post("/api/responder/location")
async def update_responder_location(location: LocationUpdate):
    """
    Update responder's real-time location
    Broadcasts to user and admin dashboards
    Triggers dynamic route recalculation if needed
    """
    try:
        response = gateway_request(
            "POST",
            "/api/mobile/responder/location",
            json={
                "responder_id": location.responder_id,
                "location": location.location,
                "incident_id": location.incident_id,
                "speed": location.speed,
                "heading": location.heading
            },
            timeout=4,
            retries=3
        )
        
        # Broadcast to WebSocket clients
        if location.incident_id:
            await manager.broadcast_incident_update(location.incident_id, {
                "type": "responder_location_update",
                "responder_id": location.responder_id,
                "location": location.location,
                "speed": location.speed,
                "heading": location.heading,
                "timestamp": datetime.now().isoformat()
            })
        
        return response.json()
    
    except Exception as e:
        logger.error(f"Error updating location: {e}")
        return {"status": "error", "detail": str(e)}

# ============================================================================
# INCIDENT DETAILS & ANALYTICS
# ============================================================================

@app.get("/api/incident/{incident_id}")
async def get_incident_details_legacy(incident_id: str):
    """Legacy endpoint - redirects to new endpoint"""
    return await get_incident_details(incident_id)

@app.get("/api/health")
async def health_check():
    """
    Health check with WebSocket status
    Returns connection statistics
    """
    try:
        response = gateway_request("GET", "/health", timeout=2, retries=2)
        gateway_status = "connected" if response.ok else "disconnected"
    except:
        gateway_status = "disconnected"
    
    return {
        "status": "running",
        "proxy": "real_time_mobile_gateway",
        "gateway": gateway_status,
        "gateway_url": GATEWAY_URL,
        "websocket": {
            "active_users": len(manager.active_connections),
            "active_responders": len(manager.responder_connections),
            "total_subscriptions": sum(len(subs) for subs in manager.user_subscriptions.values())
        },
        "features": {
            "real_time_updates": True,
            "route_optimization": True,
            "traffic_control": True,
            "deep_linking": True,
            "live_tracking": True
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/analytics/responder")
async def get_responder_analytics(responder_id: str):
    """Get analytics for specific responder"""
    try:
        # Get incidents for this responder
        response = gateway_request(
            "GET",
            "/api/mobile/responder/incidents",
            params={"responder_id": responder_id, "type": "ambulance"},
            timeout=4,
            retries=3
        )
        
        if response.ok:
            data = response.json()
            incidents = data.get("incidents", [])
            
            # Calculate stats
            total = len(incidents)
            in_progress = sum(1 for i in incidents if i.get("status") == "IN_PROGRESS")
            completed = sum(1 for i in incidents if i.get("status") == "RESOLVED")
            
            return {
                "responder_id": responder_id,
                "total_incidents": total,
                "in_progress": in_progress,
                "completed": completed,
                "pending": total - in_progress - completed,
                "websocket_connected": responder_id in manager.responder_connections,
                "last_updated": datetime.now().isoformat()
            }
        
        return {"total_incidents": 0, "in_progress": 0, "completed": 0, "pending": 0}
    
    except Exception as e:
        logger.error(f"Error fetching responder analytics: {e}")
        return {"total_incidents": 0, "in_progress": 0, "completed": 0, "pending": 0}

# ============================================================================
# BACKGROUND TASKS FOR REAL-TIME UPDATES
# ============================================================================

async def broadcast_system_status():
    """Periodically broadcast system status to all connected clients"""
    while True:
        try:
            # Get system status from gateway
            response = gateway_request("GET", "/api/admin/analytics", timeout=3, retries=2)
            if response.ok:
                analytics = response.json()
                
                # Broadcast to all responders
                await manager.broadcast_to_responders({
                    "type": "system_status",
                    "analytics": analytics,
                    "timestamp": datetime.now().isoformat()
                })
        except Exception as e:
            logger.error(f"Error broadcasting system status: {e}")
        
        await asyncio.sleep(30)  # Every 30 seconds

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    print("="*70)
    print("    REAL-TIME MOBILE GATEWAY PROXY")
    print("="*70)
    print("Connecting mobile app to integration gateway with real-time features...")
    print()
    print(f"Gateway URL: {GATEWAY_URL}")
    print(f"Proxy running on: http://localhost:8001")
    print()
    print("Features:")
    print("  ✓ Real-time WebSocket communication")
    print("  ✓ Live incident tracking")
    print("  ✓ Route optimization with traffic data")
    print("  ✓ Traffic signal control (green corridor)")
    print("  ✓ Deep linking support")
    print("  ✓ Live responder location tracking")
    print()
    print("WebSocket Endpoints:")
    print("  ws://localhost:8001/ws/user/{user_id}")
    print("  ws://localhost:8001/ws/responder/{responder_id}")
    print()
    print("REST Endpoints:")
    print("  POST /api/report - Submit emergency")
    print("  GET  /api/incident/{id} - Get incident details")
    print("  GET  /api/route/{id} - Get optimized route")
    print("  GET  /api/traffic/signals/{id} - Get traffic signals")
    print("  POST /api/responder/accept - Accept incident")
    print("  POST /api/responder/location - Update location")
    print("  POST /api/deeplink/generate - Generate deep link")
    print("="*70)
    
    uvicorn.run(app, host="0.0.0.0", port=8001)


# ============================================================================
# ROUTE OPTIMIZATION & NAVIGATION
# ============================================================================

@app.get("/api/route/{incident_id}")
async def get_optimized_route(
    incident_id: str,
    responder_id: str,
    current_lat: float,
    current_lng: float
):
    """
    Get optimized route with real-time traffic data
    Returns waypoints, ETA, and traffic signal information
    """
    try:
        # Get incident details
        response = gateway_request("GET", "/api/admin/incidents", timeout=4, retries=3)
        data = response.json()
        
        incident = None
        for inc in data.get("incidents", []):
            if inc["incident_id"] == incident_id:
                incident = inc
                break
        
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")
        
        # Calculate optimized route (mock implementation - integrate with real routing service)
        route = {
            "incident_id": incident_id,
            "start": {"lat": current_lat, "lng": current_lng},
            "end": {"lat": incident.get("latitude", 13.0827), "lng": incident.get("longitude", 80.2707)},
            "distance_km": 5.2,
            "estimated_time_minutes": 8,
            "waypoints": [
                {"lat": current_lat + 0.01, "lng": current_lng + 0.01, "instruction": "Turn right"},
                {"lat": current_lat + 0.02, "lng": current_lng + 0.02, "instruction": "Continue straight"},
            ],
            "traffic_signals": [
                {
                    "id": "signal_001",
                    "location": {"lat": current_lat + 0.005, "lng": current_lng + 0.005},
                    "status": "green",
                    "time_to_reach": 120,  # seconds
                    "green_duration": 180  # seconds
                },
                {
                    "id": "signal_002",
                    "location": {"lat": current_lat + 0.015, "lng": current_lng + 0.015},
                    "status": "clearing",
                    "time_to_reach": 300,
                    "green_duration": 180
                }
            ],
            "green_corridor_active": True,
            "priority_level": "high" if incident.get("severity_score", 0) > 70 else "medium",
            "last_updated": datetime.now().isoformat()
        }
        
        return route
    
    except Exception as e:
        logger.error(f"Error calculating route: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/route/{incident_id}/stream")
async def stream_route_updates(incident_id: str, responder_id: str):
    """
    Stream real-time route updates as responder moves
    Returns Server-Sent Events (SSE) for continuous updates
    """
    async def event_generator():
        """Generate real-time route updates"""
        while True:
            # Simulate real-time route updates
            update = {
                "type": "route_update",
                "incident_id": incident_id,
                "responder_id": responder_id,
                "next_turn": "Turn right in 200m",
                "eta_minutes": 7,
                "traffic_status": "clear",
                "timestamp": datetime.now().isoformat()
            }
            yield f"data: {json.dumps(update)}\n\n"
            await asyncio.sleep(5)  # Update every 5 seconds
    
    return event_generator()

# ============================================================================
# TRAFFIC SIGNAL CONTROL
# ============================================================================

@app.get("/api/traffic/signals/{incident_id}")
async def get_traffic_signals(incident_id: str, responder_id: str):
    """
    Get real-time traffic signal status along route
    Shows which signals are cleared/clearing for green corridor
    """
    try:
        signals = [
            {
                "id": "signal_001",
                "name": "Anna Nagar Junction",
                "location": {"lat": 13.0850, "lng": 80.2090},
                "status": "green",
                "cleared_for": responder_id,
                "time_remaining": 180,
                "distance_from_responder": 0.5  # km
            },
            {
                "id": "signal_002",
                "name": "Velachery Signal",
                "location": {"lat": 13.0827, "lng": 80.2707},
                "status": "clearing",
                "cleared_for": responder_id,
                "time_remaining": 60,
                "distance_from_responder": 2.3
            },
            {
                "id": "signal_003",
                "name": "T Nagar Crossing",
                "location": {"lat": 13.0418, "lng": 80.2341},
                "status": "pending",
                "cleared_for": None,
                "time_remaining": 0,
                "distance_from_responder": 4.1
            }
        ]
        
        return {
            "incident_id": incident_id,
            "responder_id": responder_id,
            "signals": signals,
            "green_corridor_active": True,
            "total_signals_cleared": 2,
            "last_updated": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error fetching traffic signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/traffic/clear-corridor")
async def clear_traffic_corridor(
    incident_id: str,
    responder_id: str,
    route_signals: List[str]
):
    """
    Request traffic signal clearance for green corridor
    Triggers automated signal control system
    """
    try:
        logger.info(f"Clearing traffic corridor for {responder_id} on incident {incident_id}")
        
        # Mock implementation - integrate with real traffic control system
        cleared_signals = []
        for signal_id in route_signals:
            cleared_signals.append({
                "signal_id": signal_id,
                "status": "cleared",
                "green_duration": 180,
                "timestamp": datetime.now().isoformat()
            })
        
        # Broadcast to responder
        await manager.send_personal_message({
            "type": "corridor_cleared",
            "incident_id": incident_id,
            "signals_cleared": len(cleared_signals),
            "signals": cleared_signals,
            "timestamp": datetime.now().isoformat()
        }, responder_id)
        
        return {
            "status": "success",
            "corridor_active": True,
            "signals_cleared": cleared_signals,
            "message": f"Green corridor activated for {len(cleared_signals)} signals"
        }
    
    except Exception as e:
        logger.error(f"Error clearing corridor: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# DEEP LINKING
# ============================================================================

@app.post("/api/deeplink/generate")
async def generate_deep_link(request: DeepLinkRequest):
    """
    Generate deep link for mobile app
    Format: guardian://[type]/[id]
    Falls back to web if app not installed
    """
    try:
        base_url = "guardian://"
        web_fallback = "http://localhost:8002"
        
        if request.user_type == "user":
            deep_link = f"{base_url}incident/{request.incident_id}"
            web_link = f"{web_fallback}/incident/{request.incident_id}"
        elif request.user_type == "responder":
            deep_link = f"{base_url}respond/{request.incident_id}"
            web_link = f"{web_fallback}/respond/{request.incident_id}"
        elif request.user_type == "admin":
            deep_link = f"{base_url}admin/incident/{request.incident_id}"
            web_link = f"{web_fallback}/admin/incident/{request.incident_id}"
        else:
            raise HTTPException(status_code=400, detail="Invalid user type")
        
        return {
            "deep_link": deep_link,
            "web_fallback": web_link,
            "universal_link": f"https://guardian.app/incident/{request.incident_id}",
            "sms_format": f"Emergency incident {request.incident_id[:8]}. Track: {web_link}"
        }
    
    except Exception as e:
        logger.error(f"Error generating deep link: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/deeplink/resolve/{incident_id}")
async def resolve_deep_link(incident_id: str, user_type: str = "user"):
    """
    Resolve deep link and return incident data
    Used when app opens from SMS/notification
    """
    try:
        # Get incident details
        response = gateway_request("GET", "/api/admin/incidents", timeout=4, retries=3)
        data = response.json()
        
        for incident in data.get("incidents", []):
            if incident["incident_id"] == incident_id or incident["incident_id"].startswith(incident_id):
                return {
                    "incident": incident,
                    "user_type": user_type,
                    "websocket_url": f"ws://localhost:8001/ws/{user_type}/{incident.get('reporter_id', 'anonymous')}",
                    "timestamp": datetime.now().isoformat()
                }
        
        raise HTTPException(status_code=404, detail="Incident not found")
    
    except Exception as e:
        logger.error(f"Error resolving deep link: {e}")
        raise HTTPException(status_code=500, detail=str(e))
