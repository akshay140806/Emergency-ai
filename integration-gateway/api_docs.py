"""
OpenAPI/Swagger Documentation Generator for Emergency AI Gateway
Auto-generates API documentation from code structure and models
"""

from typing import Dict, Any, List


class APIDocumentationGenerator:
    """Generates comprehensive API documentation"""
    
    @staticmethod
    def generate_swagger_spec() -> Dict[str, Any]:
        """Generate complete OpenAPI 3.0 specification"""
        
        spec: Dict[str, Any] = {
            "openapi": "3.0.0",
            "info": {
                "title": "Emergency AI Gateway API",
                "description": """
Emergency AI Gateway provides real-time emergency incident management,
classification, and coordination across multiple response interfaces.

**Features:**
- Real-time incident classification via ML backend
- Multi-channel incident reporting (text, voice, image)
- WebSocket support for live updates
- Admin and user dashboards
- Mobile responder coordination
- Automatic duplicate detection
                """,
                "version": "1.0.0",
                "contact": {
                    "name": "Emergency AI Support",
                    "email": "support@emergencyai.local"
                },
                "license": {
                    "name": "MIT"
                }
            },
            "servers": [
                {
                    "url": "http://localhost:5000",
                    "description": "Development server"
                },
                {
                    "url": "https://gateway.emergencyai.local",
                    "description": "Production server"
                }
            ],
            "paths": APIDocumentationGenerator._generate_paths(),
            "components": APIDocumentationGenerator._generate_components()
        }
        
        return spec
    
    @staticmethod
    def _generate_paths() -> Dict[str, Any]:
        """Generate OpenAPI paths/endpoints"""
        
        return {
            "/health": {
                "get": {
                    "summary": "Health Check",
                    "description": "Check gateway and component health status",
                    "operationId": "health_check",
                    "tags": ["System"],
                    "responses": {
                        "200": {
                            "description": "Health status",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/HealthCheckResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/user/report": {
                "post": {
                    "summary": "Create Emergency Report",
                    "description": "Submit a new emergency report from user",
                    "operationId": "create_emergency_report",
                    "tags": ["User Reports"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/EmergencyReport"}
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "Incident created",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/IncidentModel"}
                                }
                            }
                        },
                        "400": {
                            "description": "Validation error",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/user/incidents": {
                "get": {
                    "summary": "Get User Incidents",
                    "description": "Retrieve incidents visible to user",
                    "operationId": "get_user_incidents",
                    "tags": ["User Reports"],
                    "parameters": [
                        {
                            "name": "status",
                            "in": "query",
                            "description": "Filter by status",
                            "schema": {
                                "type": "string",
                                "enum": ["PENDING", "IN_PROGRESS", "RESOLVED"]
                            }
                        },
                        {
                            "name": "limit",
                            "in": "query",
                            "description": "Maximum incidents to return",
                            "schema": {"type": "integer", "default": 50}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "List of incidents",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/IncidentsListResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/admin/incidents": {
                "get": {
                    "summary": "Get All Incidents",
                    "description": "Retrieve all incidents (admin only)",
                    "operationId": "get_admin_incidents",
                    "tags": ["Admin"],
                    "parameters": [
                        {
                            "name": "status",
                            "in": "query",
                            "description": "Filter by status",
                            "schema": {"type": "string"}
                        },
                        {
                            "name": "incident_type",
                            "in": "query",
                            "description": "Filter by incident type",
                            "schema": {"type": "string"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "All incidents with statistics",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/IncidentsListResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/incidents/{incident_id}": {
                "get": {
                    "summary": "Get Incident Details",
                    "description": "Retrieve detailed information about specific incident",
                    "operationId": "get_incident_details",
                    "tags": ["Incidents"],
                    "parameters": [
                        {
                            "name": "incident_id",
                            "in": "path",
                            "required": True,
                            "description": "Incident ID",
                            "schema": {"type": "string"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Incident details",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/IncidentModel"}
                                }
                            }
                        },
                        "404": {
                            "description": "Incident not found"
                        }
                    }
                },
                "put": {
                    "summary": "Update Incident",
                    "description": "Update incident status and details",
                    "operationId": "update_incident",
                    "tags": ["Incidents"],
                    "parameters": [
                        {
                            "name": "incident_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"}
                        }
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/IncidentUpdateModel"}
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Incident updated",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/IncidentModel"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/incidents/{incident_id}/assign": {
                "post": {
                    "summary": "Assign Responders",
                    "description": "Assign responders to an incident",
                    "operationId": "assign_responders",
                    "tags": ["Incidents"],
                    "parameters": [
                        {
                            "name": "incident_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"}
                        }
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "responder_ids": {
                                            "type": "array",
                                            "items": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Responders assigned",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/IncidentModel"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/classify/text": {
                "post": {
                    "summary": "Classify Text",
                    "description": "Classify text emergency report",
                    "operationId": "classify_text",
                    "tags": ["Classification"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["text"],
                                    "properties": {
                                        "text": {"type": "string"},
                                        "language": {"type": "string", "default": "english"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Classification result",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/MLClassificationResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/classify/voice": {
                "post": {
                    "summary": "Classify Voice",
                    "description": "Classify voice emergency report",
                    "operationId": "classify_voice",
                    "tags": ["Classification"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "audio": {
                                            "type": "string",
                                            "format": "binary",
                                            "description": "Audio file (mp3, wav)"
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Voice classification",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/MLClassificationResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/classify/image": {
                "post": {
                    "summary": "Analyze Image",
                    "description": "Analyze image for incident detection",
                    "operationId": "classify_image",
                    "tags": ["Classification"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "image": {
                                            "type": "string",
                                            "format": "binary"
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Image analysis",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/MLClassificationResponse"}
                                }
                            }
                        }
                    }
                }
            },
            "/api/admin/statistics": {
                "get": {
                    "summary": "Get Statistics",
                    "description": "Get system-wide incident statistics",
                    "operationId": "get_statistics",
                    "tags": ["Admin"],
                    "responses": {
                        "200": {
                            "description": "Statistics",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/StatisticsResponse"}
                                }
                            }
                        }
                    }
                }
            }
        }
    
    @staticmethod
    def _generate_components() -> Dict[str, Any]:
        """Generate OpenAPI components (schemas, security, etc)"""
        
        return {
            "schemas": {
                "LocationModel": {
                    "type": "object",
                    "properties": {
                        "latitude": {"type": "number"},
                        "longitude": {"type": "number"},
                        "address": {"type": "string"},
                        "area": {"type": "string"}
                    }
                },
                "EmergencyReport": {
                    "type": "object",
                    "required": ["incident_type"],
                    "properties": {
                        "text": {"type": "string"},
                        "incident_type": {"type": "string"},
                        "severity_score": {"type": "integer", "minimum": 0, "maximum": 100},
                        "location": {"$ref": "#/components/schemas/LocationModel"},
                        "reporter_phone": {"type": "string"},
                        "reporter_name": {"type": "string"},
                        "language": {"type": "string"},
                        "source": {"type": "string"}
                    }
                },
                "IncidentModel": {
                    "type": "object",
                    "properties": {
                        "incident_id": {"type": "string"},
                        "timestamp": {"type": "string", "format": "date-time"},
                        "location": {"$ref": "#/components/schemas/LocationModel"},
                        "incident_type": {"type": "string"},
                        "severity_score": {"type": "integer"},
                        "confidence": {"type": "number"},
                        "status": {"type": "string"},
                        "assigned_responders": {"type": "array", "items": {"type": "string"}},
                        "description": {"type": "string"}
                    }
                },
                "IncidentUpdateModel": {
                    "type": "object",
                    "required": ["incident_id", "status"],
                    "properties": {
                        "incident_id": {"type": "string"},
                        "status": {"type": "string"},
                        "assigned_responders": {"type": "array"},
                        "notes": {"type": "string"}
                    }
                },
                "HealthCheckResponse": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string"},
                        "timestamp": {"type": "string", "format": "date-time"},
                        "components": {"type": "object"}
                    }
                },
                "StatisticsResponse": {
                    "type": "object",
                    "properties": {
                        "total": {"type": "integer"},
                        "pending": {"type": "integer"},
                        "in_progress": {"type": "integer"},
                        "resolved": {"type": "integer"},
                        "average_severity": {"type": "number"}
                    }
                },
                "IncidentsListResponse": {
                    "type": "object",
                    "properties": {
                        "incidents": {"type": "array", "items": {"$ref": "#/components/schemas/IncidentModel"}},
                        "total_count": {"type": "integer"},
                        "statistics": {"$ref": "#/components/schemas/StatisticsResponse"}
                    }
                },
                "MLClassificationResponse": {
                    "type": "object",
                    "properties": {
                        "incident_type": {"type": "string"},
                        "severity_score": {"type": "integer"},
                        "confidence": {"type": "number"},
                        "description": {"type": "string"}
                    }
                },
                "ErrorResponse": {
                    "type": "object",
                    "properties": {
                        "error": {"type": "string"},
                        "error_code": {"type": "string"},
                        "details": {"type": "object"},
                        "timestamp": {"type": "string", "format": "date-time"}
                    }
                }
            },
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT"
                },
                "apiKey": {
                    "type": "apiKey",
                    "in": "header",
                    "name": "X-API-Key"
                }
            }
        }
    
    @staticmethod
    def generate_markdown_docs() -> str:
        """Generate markdown API documentation"""
        
        doc = """# Emergency AI Gateway API Documentation

## Overview

The Emergency AI Gateway is a real-time emergency incident management system that:
- Classifies emergency incidents via ML backend
- Supports multiple input channels (text, voice, image)
- Provides real-time updates via WebSocket
- Coordinates responders across multiple interfaces

## Quick Start

### Base URL
- Development: `http://localhost:5000`
- Production: `https://gateway.emergencyai.local`

### Authentication
Current version uses API Key authentication:
```
X-API-Key: your-api-key-here
```

## Core Endpoints

### 1. Emergency Reporting

#### Create Emergency Report
```
POST /api/user/report
Content-Type: application/json

{
    "text": "Fire at apartment building",
    "incident_type": "FIRE",
    "severity_score": 95,
    "location": {
        "latitude": 13.0827,
        "longitude": 80.2707,
        "address": "Anna Nagar, Chennai"
    },
    "reporter_phone": "+91-9876543210"
}
```

**Response (201 Created):**
```json
{
    "incident_id": "INC-20240308-001",
    "timestamp": "2024-03-08T10:30:00Z",
    "status": "PENDING",
    "severity_score": 95
}
```

### 2. Incident Management

#### Get All Incidents (Admin)
```
GET /api/admin/incidents?status=PENDING&limit=50
```

#### Get Specific Incident
```
GET /api/incidents/{incident_id}
```

#### Update Incident
```
PUT /api/incidents/{incident_id}
Content-Type: application/json

{
    "status": "IN_PROGRESS",
    "assigned_responders": ["RES-001", "RES-002"]
}
```

### 3. Classification Endpoints

#### Classify Text
```
POST /api/classify/text
Content-Type: application/json

{
    "text": "Help, medical emergency",
    "language": "english"
}
```

**Response:**
```json
{
    "incident_type": "MEDICAL",
    "severity_score": 85,
    "confidence": 0.92,
    "description": "Patient requires immediate medical assistance"
}
```

#### Classify Voice
```
POST /api/classify/voice
Content-Type: multipart/form-data

File: audio.mp3
```

#### Analyze Image
```
POST /api/classify/image
Content-Type: multipart/form-data

File: incident.jpg
```

### 4. System Health

#### Health Check
```
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-03-08T10:30:00Z",
    "components": {
        "ml_backend": "connected",
        "user_dashboard": "connected",
        "admin_dashboard": "connected",
        "mobile_app": "connected"
    }
}
```

## WebSocket Events

Connect to WebSocket for real-time updates:

### User Dashboard (`/user` namespace)
```
ws://localhost:5000/socket.io?transport=websocket
// Listen on '/user' namespace
socket.on('incident_update', (data) => {
    console.log('New incident:', data);
});
```

### Admin Dashboard (`/admin` namespace)
```
// Provides statistics and all incidents
socket.on('incident_update', (data) => {
    console.log('Statistics:', data.statistics);
});
```

### Mobile App (`/mobile` namespace)
```
// Only receives relevant incidents for responder type
socket.on('incident_alert', (data) => {
    console.log('Alert:', data.incident);
});
```

## Error Handling

All errors follow standard format:

```json
{
    "error": "Invalid incident type",
    "error_code": "VALIDATION_ERROR",
    "details": {
        "field": "incident_type",
        "value": "INVALID"
    },
    "timestamp": "2024-03-08T10:30:00Z"
}
```

### Common Error Codes
- `VALIDATION_ERROR` - Request validation failed
- `NOT_FOUND` - Resource not found
- `DUPLICATE_INCIDENT` - Duplicate incident detected
- `SERVICE_UNAVAILABLE` - ML backend unavailable
- `INTERNAL_ERROR` - Server error

## Rate Limiting

Current limits:
- 100 requests per minute per API key
- 10 concurrent WebSocket connections
- Max file upload: 50MB

## Examples

### Python
```python
import requests
import json

url = "http://localhost:5000/api/user/report"
payload = {
    "text": "Fire at building",
    "incident_type": "FIRE",
    "severity_score": 95,
    "location": {
        "latitude": 13.0827,
        "longitude": 80.2707,
        "address": "Chennai"
    }
}

response = requests.post(url, json=payload)
print(response.json())
```

### JavaScript
```javascript
const axios = require('axios');

axios.post('http://localhost:5000/api/user/report', {
    text: "Fire at building",
    incident_type: "FIRE",
    severity_score: 95,
    location: {
        latitude: 13.0827,
        longitude: 80.2707,
        address: "Chennai"
    }
})
.then(response => console.log(response.data))
.catch(error => console.error(error));
```

## Support

For issues or questions:
- Email: support@emergencyai.local
- Documentation: https://docs.emergencyai.local
- Status: https://status.emergencyai.local
"""
        return doc


if __name__ == "__main__":
    import json
    
    # Generate and print OpenAPI spec
    generator = APIDocumentationGenerator()
    spec = generator.generate_swagger_spec()
    
    print("=" * 60)
    print("OpenAPI 3.0 Specification")
    print("=" * 60)
    print(json.dumps(spec, indent=2))
    
    print("\n" + "=" * 60)
    print("Markdown Documentation")
    print("=" * 60)
    print(generator.generate_markdown_docs())
