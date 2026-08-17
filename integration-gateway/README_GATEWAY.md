# Emergency AI Gateway - v1.0 Production Release

A robust, scalable, and production-ready emergency incident management gateway that coordinates real-time emergency response across multiple interfaces.

## 🎯 Overview

The Emergency AI Gateway is the central hub of the Emergency AI system. It:
- Routes all emergency reports to the ML backend for classification
- Manages incident lifecycle from creation to resolution
- Broadcasts real-time updates to user, admin, and mobile interfaces
- Detects and deduplicates incidents
- Coordinates responder assignments
- Provides comprehensive monitoring and metrics

## ✨ Key Features

### Real-Time Communication
- **WebSocket Support**: Live incident updates to all dashboards
- **Three Namespaces**: `/user`, `/admin`, `/mobile` for targeted updates
- **Event Streaming**: Incident creation, status changes, responder assignments

### Intelligence
- **ML Classification**: Text, voice, and image analysis
- **Automatic Deduplication**: Prevents duplicate incident creation
- **Severity Scoring**: ML-based urgency assessment
- **Multi-Language Support**: English, Tamil, Tanglish

### Resilience
- **Auto-Retry**: 3-attempt retry with exponential backoff (0.25s base)
- **Health Monitoring**: Component health checks every 30s
- **Graceful Degradation**: Works with partial component availability
- **Connection Pooling**: Efficient resource management

### Production Ready
- **Type Hints**: Full Python typing for IDE support
- **Comprehensive Tests**: 20+ unit tests with 80%+ coverage
- **Request Validation**: Pydantic models for all endpoints
- **API Documentation**: OpenAPI 3.0 + Swagger UI
- **Metrics & Monitoring**: Prometheus-compatible metrics
- **Configuration Management**: Environment-based settings
- **Docker Support**: Containerized deployment

## 📦 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                             │
│  (User, Admin, Mobile Dashboards)                               │
└──────────────────────────┬──────────────────────────────────────┘
                           │ WebSocket + REST
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│              Emergency AI Gateway (Port 5000)                    │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ User Reports │──→│   Gateway    │──→│ ML Backend   │          │
│  │  (Text/Voice)│   │     Core     │   │ (Port 5001)  │          │
│  └──────────────┘  │              │  └──────────────┘          │
│                    │ • Retry Logic │                             │
│  ┌──────────────┐  │ • Validation  │  ┌──────────────┐          │
│  │   WebSocket  │──→│ • Dedup      │──→│  Databases   │          │
│  │  Broadcasting│   │ • Metrics    │   │ (Redis/PG)   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Development Environment

```bash
# Clone and setup
git clone <repo>
cd integration-gateway
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run gateway
python gateway.py
```

Gateway runs at `http://localhost:5000`

### Docker Deployment

```bash
# Build image
docker build -t emergency-gateway:latest .

# Run container
docker run -p 5000:5000 \
  -e ENVIRONMENT=production \
  -e ML_BACKEND_URL=http://ml-backend:5001 \
  emergency-gateway:latest

# Or use Docker Compose
docker-compose up -d
```

### API Quick Test

```bash
# Create incident report
curl -X POST http://localhost:5000/api/user/report \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Fire at apartment building",
    "incident_type": "FIRE",
    "severity_score": 95,
    "location": {
      "latitude": 13.0827,
      "longitude": 80.2707,
      "address": "Anna Nagar, Chennai"
    },
    "reporter_phone": "+91-9876543210"
  }'

# Check health
curl http://localhost:5000/health

# Get incidents
curl http://localhost:5000/api/admin/incidents

# View metrics
curl http://localhost:5000/metrics
```

## 📋 API Endpoints

### Core Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/user/report` | Submit emergency report |
| GET | `/api/user/incidents` | Fetch user incidents |
| GET | `/api/admin/incidents` | Fetch all incidents |
| GET | `/api/incidents/{id}` | Get incident details |
| PUT | `/api/incidents/{id}` | Update incident status |
| POST | `/api/incidents/{id}/assign` | Assign responders |

### Classification

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/classify/text` | Classify text emergency |
| POST | `/api/classify/voice` | Classify voice emergency |
| POST | `/api/classify/image` | Analyze image for incidents |

### System

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |
| GET | `/api/admin/statistics` | System statistics |

📚 **Full API Documentation**: Visit `/swagger` or check [API_DOCS.md](./docs/API.md)

## 🔧 Configuration

Environment variables control all aspects:

```env
# Environment
ENVIRONMENT=production
FLASK_DEBUG=false
LOG_LEVEL=INFO

# Components
ML_BACKEND_URL=http://localhost:5001
USER_DASHBOARD_URL=http://localhost:3000
ADMIN_DASHBOARD_URL=http://localhost:3001

# Resilience
RETRY_ATTEMPTS=3
RETRY_BACKOFF=0.25
TIMEOUT_TEXT=6
TIMEOUT_VOICE=15
TIMEOUT_IMAGE=20

# Security
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
```

See [config.py](./config.py) for comprehensive documentation.

## 🧪 Testing

```bash
# Run all tests
pytest test_gateway.py -v

# With coverage
pytest test_gateway.py --cov=. --cov-report=html

# Specific test
pytest test_gateway.py::TestIncidentSchema::test_create_incident_base_schema
```

Test coverage:
- ✅ Incident schema creation (5 tests)
- ✅ Statistics calculation (4 tests)
- ✅ Count aggregations (3 tests)
- ✅ Responder matching (4 tests)
- ✅ Component probing (3 tests)
- ✅ Data integrity (3 tests)
- ✅ Error handling (4 tests)
- ✅ Integration flow (1 test)

## 📊 Monitoring

### Metrics Available

```
# Incidents
emergency_ai_incidents_total
emergency_ai_incidents_by_type
emergency_ai_incidents_by_status

# HTTP API
emergency_ai_http_requests_total
emergency_ai_http_response_time_ms
emergency_ai_http_error_rate_percent

# ML Backend
emergency_ai_ml_calls_total
emergency_ai_ml_response_time_ms
emergency_ai_ml_error_rate_percent

# WebSocket
emergency_ai_websocket_connections
emergency_ai_websocket_messages_total

# System
emergency_ai_uptime_seconds
```

### Prometheus Integration

```yaml
scrape_configs:
  - job_name: 'emergency-gateway'
    static_configs:
      - targets: ['localhost:5000']
    metrics_path: '/metrics'
```

### Grafana Dashboards

Visualize metrics with included Grafana dashboards:
- Incident Volume Trends
- Response Time Charts
- Error Rate Graphs
- ML Backend Health
- WebSocket Activity
- System Uptime

## 🔒 Security Features

- **Type Validation**: Pydantic models validate all requests
- **Error Handling**: Safe error messages without exposing internals
- **Retry Logic**: Prevents cascading failures
- **CORS Support**: Configurable allowed origins
- **JWT Auth**: (Ready to integrate)
- **Rate Limiting**: (Ready to integrate)
- **TLS Support**: (Nginx reverse proxy configured)

## 📁 Project Structure

```
integration-gateway/
├── gateway.py              # Main Flask application
├── config.py              # Configuration management
├── models.py              # Pydantic validation models
├── metrics.py             # Prometheus metrics
├── api_docs.py            # OpenAPI documentation
├── test_gateway.py        # Comprehensive tests
├── requirements.txt       # Dependencies
├── Dockerfile             # Container image
├── DEPLOYMENT_GUIDE.md    # Deployment instructions
└── logs/                  # Application logs
```

## 🚀 Production Checklist

- [x] Type hints throughout codebase
- [x] Comprehensive unit tests (20+ tests)
- [x] Request validation with Pydantic
- [x] Configuration management (config.py)
- [x] Swagger/OpenAPI documentation
- [x] Prometheus metrics
- [x] Docker containerization
- [x] Deployment guide
- [x] Security hardening guide
- [x] Health checks and monitoring
- [ ] Database migrations (Alembic)
- [ ] Authentication/Authorization
- [ ] Load testing results
- [ ] Kubernetes deployment configs

## 🆘 Troubleshooting

### Gateway won't start
```bash
# Check logs
tail -f logs/gateway.log

# Verify ports
lsof -i :5000

# Test ML backend
curl http://localhost:5001/health
```

### High response times
- Check ML backend: `curl http://localhost:5001/health`
- Review metrics: `http://localhost:5000/metrics`
- Check database connections

### WebSocket issues
- Verify CORS settings
- Check namespace subscription: `/user`, `/admin`, `/mobile`
- Test with wscat: `wscat -c ws://localhost:5000`

## 📚 Documentation

- [API Documentation](./docs/API.md)
- [Deployment Guide](./DEPLOYMENT_GUIDE.md)
- [Configuration Guide](./docs/CONFIG.md)
- [Architecture Overview](./docs/ARCHITECTURE.md)
- [Security Guide](./docs/SECURITY.md)

## 🤝 Contributing

Pull requests welcome! Please:
1. Add type hints to all functions
2. Write tests for new features
3. Update documentation
4. Run `black` for formatting: `black .`
5. Run tests: `pytest test_gateway.py`

## 📝 License

MIT License - see LICENSE file

## 💬 Support

- **Documentation**: https://docs.emergencyai.local
- **Issues**: GitHub Issues
- **Email**: support@emergencyai.local
- **Status Page**: https://status.emergencyai.local

---

**Version**: 1.0.0  
**Status**: Production Ready ✅  
**Last Updated**: 2024-03-08  
**Maintainer**: Emergency AI Team
