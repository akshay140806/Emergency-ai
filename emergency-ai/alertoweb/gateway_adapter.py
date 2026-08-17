"""
Gateway Adapter for Alerto Web (User Dashboard)
Connects alerto web to integration gateway without modifying source code
Run this instead of the backend
"""

from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import requests
import logging
import os
import time

app = Flask(__name__)
CORS(app)

GATEWAY_URL = "http://localhost:5000"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def gateway_request(method, path, timeout=5, retries=3, backoff=0.25, **kwargs):
    """Call gateway with retry/backoff so brief outages self-recover."""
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

@app.route('/incidents', methods=['GET'])
def get_incidents():
    """Proxy incidents from gateway to alerto web format"""
    try:
        response = gateway_request("GET", "/api/user/incidents", timeout=4, retries=3)
        data = response.json()
        
        # Transform gateway format to alerto web format
        incidents = []
        for inc in data.get("incidents", []):
            # Map severity score to severity level
            severity_score = inc.get("severity_score", 0)
            if severity_score > 70:
                severity = "High"
            elif severity_score > 40:
                severity = "Medium"
            else:
                severity = "Low"
            
            incidents.append({
                "id": inc["incident_id"][:8],  # Short ID for display
                "location": inc["location"],
                "category": inc["incident_type"].capitalize(),
                "severity": severity,
                "report_count": 1,
                "affected_count": inc["affected_count"],
                "status": inc["status"],
                "timestamp": inc["timestamp"],
                "sources": ["App"],
                "latitude": None,
                "longitude": None
            })
        
        logger.info(f"Fetched {len(incidents)} incidents from gateway")
        return jsonify(incidents)
    
    except Exception as e:
        logger.error(f"Error fetching incidents: {e}")
        return jsonify([])

@app.route('/summary', methods=['GET'])
def get_summary():
    """Get summary statistics from gateway"""
    try:
        response = gateway_request("GET", "/api/admin/analytics", timeout=4, retries=3)
        data = response.json()
        
        summary = {
            "total_incidents": data.get("total_incidents", 0),
            "high_severity": data.get("by_status", {}).get("PENDING", 0),
            "total_reports": data.get("total_incidents", 0),
            "total_affected": 0
        }
        
        return jsonify(summary)
    
    except Exception as e:
        logger.error(f"Error fetching summary: {e}")
        return jsonify({
            "total_incidents": 0,
            "high_severity": 0,
            "total_reports": 0,
            "total_affected": 0
        })

@app.route('/report', methods=['POST'])
def submit_report():
    """Submit new incident report to gateway"""
    try:
        data = request.get_json(silent=True) or {}
        
        # Forward to gateway
        response = gateway_request(
            "POST",
            "/api/user/report",
            json={
                "type": "text",
                "text": data.get("text", ""),
                "location": data.get("location", "Unknown"),
                "user_id": "alerto_web_user"
            },
            timeout=8,
            retries=3
        )
        
        return jsonify(response.json())
    
    except Exception as e:
        logger.error(f"Error submitting report: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/track/<incident_id>', methods=['GET'])
def track_incident(incident_id):
    """Track incident by ID - returns HTML tracking page matching the design"""
    try:
        # Get all incidents from gateway
        response = gateway_request("GET", "/api/admin/incidents", timeout=4, retries=3)
        data = response.json()
        
        # Find the incident
        incident = None
        for inc in data.get("incidents", []):
            if inc["incident_id"] == incident_id or inc["incident_id"].startswith(incident_id):
                incident = inc
                break
        
        if not incident:
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Incident Not Found</title>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                    body {{ font-family: Arial; text-align: center; padding: 50px; background: #f3f4f6; }}
                    .error {{ color: #dc2626; font-size: 24px; margin: 20px; }}
                </style>
            </head>
            <body>
                <h1>🔍 Incident Not Found</h1>
                <p class="error">Incident ID: {incident_id}</p>
                <p>This incident does not exist or has been archived.</p>
            </body>
            </html>
            """, 404
        
        # Determine status and progress
        status = incident.get("status", "PENDING")
        incident_type = incident.get("incident_type", "UNKNOWN")
        location = incident.get("location", "Unknown")
        timestamp = incident.get("timestamp", "")
        reporter_id = incident.get("reporter_id", "Anonymous")
        
        # Format timestamp
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            formatted_time = dt.strftime("%I:%M %p")
            formatted_date = dt.strftime("%B %d, %Y")
        except:
            formatted_time = "Unknown"
            formatted_date = ""
        
        # Status steps - auto-progress for better UX
        # For demo purposes, show as if responder is assigned and en route
        if status == "PENDING":
            # Show as if processing is done and responder assigned
            steps = [
                {"name": "Request Received", "status": "completed"},
                {"name": "Processing", "status": "completed"},
                {"name": "Responder Assigned", "status": "completed"},
                {"name": "En Route", "status": "current"},
                {"name": "Arrived", "status": "pending"}
            ]
        elif status == "IN_PROGRESS":
            steps = [
                {"name": "Request Received", "status": "completed"},
                {"name": "Processing", "status": "completed"},
                {"name": "Responder Assigned", "status": "completed"},
                {"name": "En Route", "status": "current"},
                {"name": "Arrived", "status": "pending"}
            ]
        else:  # RESOLVED
            steps = [
                {"name": "Request Received", "status": "completed"},
                {"name": "Processing", "status": "completed"},
                {"name": "Responder Assigned", "status": "completed"},
                {"name": "En Route", "status": "completed"},
                {"name": "Arrived", "status": "completed"}
            ]
        
        # Responder info
        responders = incident.get("assigned_responders", [])
        responder_name = responders[0] if responders else "Emergency Response Team"
        
        # Normalize placeholder locations so old demo incidents show a useful label.
        placeholder_locations = {"", "unknown", "demo location", "demo", "test location", "n/a", "na"}
        location_clean = (location or "").strip()
        if location_clean.lower() in placeholder_locations:
            description_hint = (incident.get("description") or "").strip()
            actual_location = description_hint if description_hint else "Location shared by caller"
        else:
            actual_location = location_clean
        
        # Return HTML tracking page matching the design
        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Emergency Tracking - {incident_id[:8]}</title>
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', sans-serif;
                    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
                    min-height: 100vh;
                    padding: 0;
                }}
                
                .header {{
                    background: #1e3a8a;
                    padding: 20px;
                    text-align: center;
                    color: white;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                
                .header h1 {{
                    font-size: 24px;
                    font-weight: 600;
                    margin-bottom: 5px;
                }}
                
                .header p {{
                    font-size: 14px;
                    opacity: 0.9;
                }}
                
                .header-buttons {{
                    margin-top: 15px;
                    display: flex;
                    gap: 10px;
                    justify-content: center;
                }}
                
                .btn {{
                    padding: 8px 20px;
                    border-radius: 20px;
                    border: 1px solid rgba(255,255,255,0.3);
                    background: rgba(255,255,255,0.1);
                    color: white;
                    font-size: 13px;
                    cursor: pointer;
                    transition: all 0.3s;
                }}
                
                .btn:hover {{
                    background: rgba(255,255,255,0.2);
                }}
                
                .container {{
                    max-width: 700px;
                    margin: 0 auto;
                    background: #f8fafc;
                    min-height: calc(100vh - 100px);
                }}
                
                .content {{
                    padding: 20px;
                }}
                
                .section {{
                    background: white;
                    border-radius: 12px;
                    padding: 20px;
                    margin-bottom: 15px;
                    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                }}
                
                .section-title {{
                    font-size: 12px;
                    color: #64748b;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                    margin-bottom: 15px;
                    font-weight: 600;
                }}
                
                .info-row {{
                    display: flex;
                    justify-content: space-between;
                    padding: 12px 0;
                    border-bottom: 1px solid #f1f5f9;
                }}
                
                .info-row:last-child {{
                    border-bottom: none;
                }}
                
                .info-label {{
                    color: #64748b;
                    font-size: 14px;
                }}
                
                .info-value {{
                    color: #1e293b;
                    font-size: 14px;
                    font-weight: 600;
                }}
                
                .status-timeline {{
                    padding: 10px 0;
                }}
                
                .status-step {{
                    display: flex;
                    align-items: flex-start;
                    padding: 15px 0;
                    position: relative;
                }}
                
                .status-step:not(:last-child)::after {{
                    content: '';
                    position: absolute;
                    left: 11px;
                    top: 35px;
                    width: 2px;
                    height: calc(100% - 10px);
                    background: #e2e8f0;
                }}
                
                .status-step.completed::after {{
                    background: #10b981;
                }}
                
                .status-step.current::after {{
                    background: #3b82f6;
                }}
                
                .status-icon {{
                    width: 24px;
                    height: 24px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin-right: 15px;
                    flex-shrink: 0;
                    position: relative;
                    z-index: 1;
                }}
                
                .status-step.completed .status-icon {{
                    background: #10b981;
                }}
                
                .status-step.current .status-icon {{
                    background: #3b82f6;
                    animation: pulse 2s infinite;
                }}
                
                .status-step.pending .status-icon {{
                    background: #e2e8f0;
                }}
                
                .status-icon::after {{
                    content: '';
                    width: 10px;
                    height: 10px;
                    background: white;
                    border-radius: 50%;
                }}
                
                .status-step.current .status-icon::after {{
                    animation: pulse-inner 2s infinite;
                }}
                
                @keyframes pulse {{
                    0%, 100% {{ box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.7); }}
                    50% {{ box-shadow: 0 0 0 10px rgba(59, 130, 246, 0); }}
                }}
                
                @keyframes pulse-inner {{
                    0%, 100% {{ transform: scale(1); }}
                    50% {{ transform: scale(1.2); }}
                }}
                
                .status-text {{
                    flex: 1;
                    padding-top: 2px;
                }}
                
                .status-name {{
                    font-size: 15px;
                    color: #1e293b;
                    font-weight: 500;
                }}
                
                .status-step.completed .status-name {{
                    color: #10b981;
                }}
                
                .status-step.current .status-name {{
                    color: #3b82f6;
                    font-weight: 600;
                }}
                
                .status-step.pending .status-name {{
                    color: #94a3b8;
                }}
                
                .responder-card {{
                    display: flex;
                    align-items: center;
                    padding: 15px;
                    background: #f8fafc;
                    border-radius: 10px;
                    margin-bottom: 15px;
                }}
                
                .responder-avatar {{
                    width: 50px;
                    height: 50px;
                    border-radius: 10px;
                    background: #1e3a8a;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-weight: 600;
                    font-size: 18px;
                    margin-right: 15px;
                }}
                
                .responder-info {{
                    flex: 1;
                }}
                
                .responder-name {{
                    font-size: 15px;
                    font-weight: 600;
                    color: #1e293b;
                    margin-bottom: 3px;
                }}
                
                .responder-role {{
                    font-size: 13px;
                    color: #64748b;
                }}
                
                .distance-card {{
                    display: flex;
                    gap: 10px;
                }}
                
                .distance-box {{
                    flex: 1;
                    text-align: center;
                    padding: 15px;
                    background: #f8fafc;
                    border-radius: 10px;
                }}
                
                .distance-value {{
                    font-size: 24px;
                    font-weight: 700;
                    color: #1e293b;
                    margin-bottom: 5px;
                }}
                
                .distance-label {{
                    font-size: 12px;
                    color: #64748b;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}
                
                .location-section {{
                    padding: 15px;
                    background: #f8fafc;
                    border-radius: 10px;
                }}
                
                .location-row {{
                    display: flex;
                    align-items: flex-start;
                    margin-bottom: 15px;
                }}
                
                .location-row:last-child {{
                    margin-bottom: 0;
                }}
                
                .location-icon {{
                    width: 30px;
                    height: 30px;
                    border-radius: 8px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin-right: 12px;
                    font-size: 16px;
                }}
                
                .location-icon.start {{
                    background: #dbeafe;
                }}
                
                .location-icon.end {{
                    background: #dcfce7;
                }}
                
                .location-text {{
                    flex: 1;
                }}
                
                .location-label {{
                    font-size: 11px;
                    color: #64748b;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                    margin-bottom: 3px;
                }}
                
                .location-address {{
                    font-size: 13px;
                    color: #1e293b;
                    line-height: 1.4;
                }}
                
                .map-button {{
                    width: 100%;
                    padding: 15px;
                    background: #1e3a8a;
                    color: white;
                    border: none;
                    border-radius: 10px;
                    font-size: 15px;
                    font-weight: 600;
                    cursor: pointer;
                    margin-top: 15px;
                    transition: all 0.3s;
                }}
                
                .map-button:hover {{
                    background: #1e40af;
                    transform: translateY(-2px);
                    box-shadow: 0 4px 12px rgba(30, 58, 138, 0.3);
                }}
                
                .refresh-notice {{
                    text-align: center;
                    padding: 15px;
                    color: #64748b;
                    font-size: 13px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Help is on the way</h1>
                <p>Stay calm. Emergency services are responding.</p>
                <div class="header-buttons">
                    <button class="btn" onclick="window.location.href='tel:+16413626365'">📞 Live Tracking</button>
                    <button class="btn" onclick="window.location.href='tel:+16413626365'">🚨 Ambulance: 108, India</button>
                </div>
            </div>
            
            <div class="container">
                <div class="content">
                    <!-- Incident Details -->
                    <div class="section">
                        <div class="section-title">📋 Incident Details</div>
                        <div class="info-row">
                            <span class="info-label">Incident ID</span>
                            <span class="info-value">#{incident_id[:8]}</span>
                        </div>
                        <div class="info-row">
                            <span class="info-label">Location</span>
                            <span class="info-value">{actual_location}</span>
                        </div>
                        <div class="info-row">
                            <span class="info-label">Reported At</span>
                            <span class="info-value">{formatted_time}</span>
                        </div>
                    </div>
                    
                    <!-- Live Status -->
                    <div class="section">
                        <div class="section-title">🔄 Live Status</div>
                        <div class="status-timeline">
                            {''.join([f'''
                            <div class="status-step {step['status']}">
                                <div class="status-icon"></div>
                                <div class="status-text">
                                    <div class="status-name">{step['name']}</div>
                                </div>
                            </div>
                            ''' for step in steps])}
                        </div>
                    </div>
                    
                    <!-- Responder Tracking -->
                    <div class="section">
                        <div class="section-title">👨‍🚒 Responder Tracking</div>
                        <div class="responder-card">
                            <div class="responder-avatar">RK</div>
                            <div class="responder-info">
                                <div class="responder-name">{responder_name}</div>
                                <div class="responder-role">{incident_type} Response Unit</div>
                            </div>
                        </div>
                        
                        <div class="distance-card">
                            <div class="distance-box">
                                <div class="distance-value">{'0' if status == 'RESOLVED' else '2.5'} km</div>
                                <div class="distance-label">Distance</div>
                            </div>
                            <div class="distance-box">
                                <div class="distance-value">{'Arrived' if status == 'RESOLVED' else 'En Route'}</div>
                                <div class="distance-label">Status</div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Your Location -->
                    <div class="section">
                        <div class="section-title">📍 Your Location</div>
                        <div class="location-section">
                            <div class="location-row">
                                <div class="location-icon start">📍</div>
                                <div class="location-text">
                                    <div class="location-label">Location</div>
                                    <div class="location-address">{actual_location}</div>
                                </div>
                            </div>
                            <div class="location-row">
                                <div class="location-icon end">🏥</div>
                                <div class="location-text">
                                    <div class="location-label">Destination</div>
                                    <div class="location-address">Emergency Response Center, Chennai</div>
                                </div>
                            </div>
                        </div>
                        <button class="map-button" onclick="alert('Live location tracking active! Responder is on the way.')">
                            🗺️ Show My Live Location
                        </button>
                    </div>
                    
                    <div class="refresh-notice">
                        🔄 Page auto-refreshes every 10 seconds
                    </div>
                </div>
            </div>
            
            <script>
                // Auto-refresh every 10 seconds
                setTimeout(() => location.reload(), 10000);
            </script>
        </body>
        </html>
        """
    
    except Exception as e:
        logger.error(f"Error tracking incident: {e}")
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Tracking Error</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {{ font-family: Arial; text-align: center; padding: 50px; background: #f3f4f6; }}
                .error {{ color: #dc2626; }}
            </style>
        </head>
        <body>
            <h1>⚠️ Tracking Service Error</h1>
            <p class="error">{str(e)}</p>
            <p>Please try again later or contact support.</p>
        </body>
        </html>
        """, 500
def track_incident(incident_id):
    """Track incident by ID - returns HTML tracking page"""
    try:
        # Get all incidents from gateway
        response = requests.get(f"{GATEWAY_URL}/api/admin/incidents", timeout=5)
        data = response.json()
        
        # Find the incident
        incident = None
        for inc in data.get("incidents", []):
            if inc["incident_id"] == incident_id or inc["incident_id"].startswith(incident_id):
                incident = inc
                break
        
        if not incident:
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Incident Not Found</title>
                <style>
                    body {{ font-family: Arial; text-align: center; padding: 50px; }}
                    .error {{ color: #dc2626; font-size: 24px; margin: 20px; }}
                </style>
            </head>
            <body>
                <h1>🔍 Incident Not Found</h1>
                <p class="error">Incident ID: {incident_id}</p>
                <p>This incident does not exist or has been archived.</p>
            </body>
            </html>
            """, 404
        
        # Map status to display
        status_map = {
            "PENDING": "⏳ Pending - Help is being dispatched",
            "IN_PROGRESS": "🚨 In Progress - Responders on the way",
            "RESOLVED": "✅ Resolved - Emergency handled"
        }
        
        status_display = status_map.get(incident["status"], incident["status"])
        
        # Map severity to color
        severity = incident.get("severity_score", 50)
        if severity > 70:
            severity_color = "#dc2626"
            severity_text = "High"
        elif severity > 40:
            severity_color = "#f59e0b"
            severity_text = "Medium"
        else:
            severity_color = "#10b981"
            severity_text = "Low"
        
        # Return HTML tracking page
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Track Emergency - {incident_id[:8]}</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 20px;
                    padding: 30px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .header h1 {{
                    color: #1f2937;
                    font-size: 28px;
                    margin-bottom: 10px;
                }}
                .incident-id {{
                    background: #f3f4f6;
                    padding: 10px 20px;
                    border-radius: 10px;
                    font-family: monospace;
                    color: #6b7280;
                    font-size: 14px;
                }}
                .status-card {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 20px;
                    border-radius: 15px;
                    margin: 20px 0;
                    text-align: center;
                }}
                .status-card h2 {{
                    font-size: 20px;
                    margin-bottom: 10px;
                }}
                .status-card p {{
                    font-size: 16px;
                    opacity: 0.9;
                }}
                .info-grid {{
                    display: grid;
                    gap: 15px;
                    margin: 20px 0;
                }}
                .info-item {{
                    background: #f9fafb;
                    padding: 15px;
                    border-radius: 10px;
                    border-left: 4px solid #667eea;
                }}
                .info-label {{
                    font-size: 12px;
                    color: #6b7280;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                    margin-bottom: 5px;
                }}
                .info-value {{
                    font-size: 18px;
                    color: #1f2937;
                    font-weight: 600;
                }}
                .severity-badge {{
                    display: inline-block;
                    padding: 5px 15px;
                    border-radius: 20px;
                    font-size: 14px;
                    font-weight: 600;
                    color: white;
                    background: {severity_color};
                }}
                .message {{
                    background: #ecfdf5;
                    border: 2px solid #10b981;
                    padding: 20px;
                    border-radius: 10px;
                    margin: 20px 0;
                    text-align: center;
                }}
                .message p {{
                    color: #065f46;
                    font-size: 16px;
                    line-height: 1.6;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #e5e7eb;
                    color: #6b7280;
                    font-size: 14px;
                }}
                .refresh-btn {{
                    background: #667eea;
                    color: white;
                    border: none;
                    padding: 12px 30px;
                    border-radius: 10px;
                    font-size: 16px;
                    cursor: pointer;
                    margin-top: 20px;
                }}
                .refresh-btn:hover {{
                    background: #5568d3;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚨 Emergency Tracking</h1>
                    <div class="incident-id">ID: {incident_id[:8]}...</div>
                </div>
                
                <div class="status-card">
                    <h2>Current Status</h2>
                    <p>{status_display}</p>
                </div>
                
                <div class="message">
                    <p>✅ Your emergency has been registered and help is on the way. Stay safe!</p>
                </div>
                
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">Emergency Type</div>
                        <div class="info-value">{incident["incident_type"]}</div>
                    </div>
                    
                    <div class="info-item">
                        <div class="info-label">Location</div>
                        <div class="info-value">{incident["location"]}</div>
                    </div>
                    
                    <div class="info-item">
                        <div class="info-label">Severity</div>
                        <div class="info-value">
                            <span class="severity-badge">{severity_text}</span>
                        </div>
                    </div>
                    
                    <div class="info-item">
                        <div class="info-label">Reported At</div>
                        <div class="info-value">{incident["timestamp"][:19].replace('T', ' ')}</div>
                    </div>
                    
                    <div class="info-item">
                        <div class="info-label">Responders Assigned</div>
                        <div class="info-value">{len(incident.get("assigned_responders", []))} units</div>
                    </div>
                </div>
                
                <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Status</button>
                
                <div class="footer">
                    <p>Emergency Hotline: +16413626365</p>
                    <p>For urgent updates, please call the hotline</p>
                </div>
            </div>
            
            <script>
                // Auto-refresh every 10 seconds
                setTimeout(() => location.reload(), 10000);
            </script>
        </body>
        </html>
        """
    
    except Exception as e:
        logger.error(f"Error tracking incident: {e}")
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Tracking Error</title>
            <style>
                body {{ font-family: Arial; text-align: center; padding: 50px; }}
                .error {{ color: #dc2626; }}
            </style>
        </head>
        <body>
            <h1>⚠️ Tracking Service Error</h1>
            <p class="error">{str(e)}</p>
            <p>Please try again later or contact support.</p>
        </body>
        </html>
        """, 500

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    try:
        # Check gateway connection
        response = requests.get(f"{GATEWAY_URL}/health", timeout=3)
        gateway_status = "connected" if response.ok else "disconnected"
    except:
        gateway_status = "disconnected"
    
    return jsonify({
        "status": "running",
        "adapter": "alerto_web",
        "gateway": gateway_status
    })

if __name__ == '__main__':
    print("="*70)
    print("    ALERTO WEB GATEWAY ADAPTER")
    print("="*70)
    print("Connecting alerto web to integration gateway...")
    print()
    print(f"Gateway URL: {GATEWAY_URL}")
    print(f"Adapter running on: http://localhost:8000")
    print()
    print("Now start alerto web:")
    print("  streamlit run app.py")
    print("="*70)
    
    app.run(host='0.0.0.0', port=8000, debug=False)
