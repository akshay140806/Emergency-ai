# Emergency AI Gateway - Deployment Guide

## Overview

This guide covers deployment of the Emergency AI Gateway in various environments: development, staging, and production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Database Setup](#database-setup)
6. [Monitoring & Logging](#monitoring--logging)
7. [Security Hardening](#security-hardening)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements
- Python 3.8+
- Docker & Docker Compose (for containerized deployment)
- Redis (for caching and sessions)
- PostgreSQL (for persistent storage)
- 2GB RAM minimum, 4GB recommended
- 20GB disk space

### Required Services
- ML Backend (Emergency AI at localhost:5001)
- User Dashboard (Port 3000)
- Admin Dashboard (Port 3001)
- Mobile App Proxy (Port 3002)

### Dependencies
```bash
pip install -r requirements.txt
```

---

## Local Development Setup

### 1. Clone and Setup

```bash
cd integration-gateway
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration

Create `.env` file:

```env
# Environment
ENVIRONMENT=development
FLASK_DEBUG=true
LOG_LEVEL=DEBUG

# Gateway
GATEWAY_HOST=0.0.0.0
GATEWAY_PORT=5000

# Component Endpoints
ML_BACKEND_URL=http://localhost:5001
USER_DASHBOARD_URL=http://localhost:3000
ADMIN_DASHBOARD_URL=http://localhost:3001
MOBILE_APP_URL=http://localhost:3002

# Retry Settings
RETRY_ATTEMPTS=3
RETRY_BACKOFF=0.25

# Timeouts (seconds)
TIMEOUT_TEXT=6
TIMEOUT_VOICE=15
TIMEOUT_IMAGE=20

# ML Settings
ML_CONFIDENCE_THRESHOLD=0.5

# CORS
ALLOWED_ORIGINS=*
```

### 3. Run Development Server

```bash
python gateway.py
```

Server will start at `http://localhost:5000`

### 4. Run Tests

```bash
pytest test_gateway.py -v
```

### 5. View Metrics

```bash
curl http://localhost:5000/metrics
```

---

## Docker Deployment

### 1. Build Docker Image

```bash
docker build -t emergency-ai-gateway:latest .
```

### 2. Run Container

```bash
docker run -d \
  --name emergency-gateway \
  -p 5000:5000 \
  -e ENVIRONMENT=production \
  -e ML_BACKEND_URL=http://ml-backend:5001 \
  -e USER_DASHBOARD_URL=http://user-dashboard:3000 \
  -e ADMIN_DASHBOARD_URL=http://admin-dashboard:3001 \
  -e ALLOWED_ORIGINS=https://yourdomain.com \
  emergency-ai-gateway:latest
```

### 3. Docker Compose (Multi-Container)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  gateway:
    image: emergency-ai-gateway:latest
    container_name: emergency-gateway
    ports:
      - "5000:5000"
    environment:
      ENVIRONMENT: production
      ML_BACKEND_URL: http://ml-backend:5001
      USER_DASHBOARD_URL: http://user-dashboard:3000
      ADMIN_DASHBOARD_URL: http://admin-dashboard:3001
      ALLOWED_ORIGINS: https://yourdomain.com
    depends_on:
      - redis
      - postgres
    networks:
      - emergency-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    container_name: emergency-redis
    ports:
      - "6379:6379"
    networks:
      - emergency-network
    restart: unless-stopped

  postgres:
    image: postgres:15-alpine
    container_name: emergency-postgres
    environment:
      POSTGRES_DB: emergency_ai
      POSTGRES_USER: emergency
      POSTGRES_PASSWORD: secure_password_123
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - emergency-network
    restart: unless-stopped

volumes:
  postgres_data:

networks:
  emergency-network:
    driver: bridge
```

Deploy:
```bash
docker-compose up -d
```

---

## Production Deployment

### 1. Use Gunicorn for WSGI Server

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 gateway:app
```

### 2. Use Nginx Reverse Proxy

```nginx
upstream emergency_gateway {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    listen 443 ssl http2;
    server_name gateway.emergencyai.local;

    ssl_certificate /etc/ssl/certs/gateway.crt;
    ssl_certificate_key /etc/ssl/private/gateway.key;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";

    location / {
        proxy_pass http://emergency_gateway;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
    }

    location /socket.io {
        proxy_pass http://emergency_gateway/socket.io;
        proxy_http_version 1.1;
        proxy_buffering off;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "Upgrade";
    }
}
```

### 3. Production Environment Settings

```env
ENVIRONMENT=production
FLASK_DEBUG=false
LOG_LEVEL=WARNING

# Database
DATABASE_URL=postgresql://emergency:password@db.emergencyai.local:5432/emergency_ai

# Redis
REDIS_URL=redis://cache.emergencyai.local:6379/0

# Security
SECRET_KEY=your-super-secret-key-min-32-chars
API_KEY_SALT=another-secret-for-hashing

# CORS - Only allow known domains
ALLOWED_ORIGINS=https://dashboard.emergencyai.local,https://mobile.emergencyai.local
```

### 4. Systemd Service

Create `/etc/systemd/system/emergency-gateway.service`:

```ini
[Unit]
Description=Emergency AI Gateway
After=network.target

[Service]
Type=notify
User=emergency
WorkingDirectory=/opt/emergency-ai
ExecStart=/opt/emergency-ai/venv/bin/gunicorn \
    -w 4 \
    -b 127.0.0.1:5000 \
    --timeout 120 \
    --access-logfile /var/log/emergency/access.log \
    --error-logfile /var/log/emergency/error.log \
    gateway:app
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable emergency-gateway
sudo systemctl start emergency-gateway
```

---

## Database Setup

### PostgreSQL Schema

```sql
-- Create database
CREATE DATABASE emergency_ai;

-- Connect to database
\c emergency_ai;

-- Incidents table
CREATE TABLE incidents (
    incident_id VARCHAR(50) PRIMARY KEY,
    timestamp TIMESTAMP,
    incident_type VARCHAR(50),
    severity_score INTEGER,
    status VARCHAR(20),
    location_lat DECIMAL(10, 8),
    location_lng DECIMAL(11, 8),
    address TEXT,
    reporter_phone VARCHAR(20),
    reporter_name VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Responders table
CREATE TABLE responders (
    responder_id VARCHAR(50) PRIMARY KEY,
    responder_type VARCHAR(20),
    name VARCHAR(100),
    status VARCHAR(20),
    current_lat DECIMAL(10, 8),
    current_lng DECIMAL(11, 8),
    phone VARCHAR(20),
    available_from TIMESTAMP,
    available_until TIMESTAMP
);

-- Assignments table
CREATE TABLE assignments (
    assignment_id VARCHAR(50) PRIMARY KEY,
    incident_id VARCHAR(50),
    responder_id VARCHAR(50),
    assigned_at TIMESTAMP,
    eta_minutes INTEGER,
    status VARCHAR(20),
    FOREIGN KEY (incident_id) REFERENCES incidents(incident_id),
    FOREIGN KEY (responder_id) REFERENCES responders(responder_id)
);

-- Index for performance
CREATE INDEX idx_incidents_timestamp ON incidents(timestamp);
CREATE INDEX idx_incidents_status ON incidents(status);
CREATE INDEX idx_incidents_type ON incidents(incident_type);
CREATE INDEX idx_responders_type ON responders(responder_type);
```

---

## Monitoring & Logging

### ELK Stack Integration

```python
# In gateway.py
from pythonjsonlogger import jsonlogger

logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)
```

### Prometheus Metrics

Access at `http://localhost:5000/metrics`

Integrate with Prometheus `prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'emergency-gateway'
    static_configs:
      - targets: ['localhost:5000']
    metrics_path: '/metrics'
    scrape_interval: 15s
```

### Grafana Dashboard

Import `grafana-dashboard.json` for visualization of:
- Incident volume
- Response times
- Error rates
- ML backend health
- WebSocket connections

---

## Security Hardening

### 1. Secret Management

Use HashiCorp Vault:

```python
import hvac

vault_client = hvac.Client(url='http://vault.emergencyai.local:8200')
secret = vault_client.secrets.kv.read_secret_version(path='emergency/gateway')
API_KEY = secret['data']['data']['api_key']
```

### 2. API Key Authentication

```python
from functools import wraps

def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('X-API-Key')
        if not token or not verify_api_key(token):
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated
```

### 3. Rate Limiting

```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/api/user/report', methods=['POST'])
@limiter.limit("10 per minute")
def create_report():
    # ...
```

### 4. HTTPS/TLS

- Enforce TLS 1.2+
- Use strong cipher suites
- Enable HSTS headers
- Implement certificate pinning for mobile

### 5. Data Encryption

```python
from cryptography.fernet import Fernet

cipher = Fernet(key)
encrypted_phone = cipher.encrypt(reporter_phone.encode())
```

---

## Troubleshooting

### Gateway Won't Start

```bash
# Check logs
tail -f venv/lib/python3.9/site-packages/flask/logs

# Verify ports are free
lsof -i :5000

# Check dependencies
pip check
```

### High Response Times

```
1. Check ML backend health: curl http://localhost:5001/health
2. Monitor CPU/Memory: htop
3. Check database connections: SELECT count(*) FROM pg_stat_activity;
4. Review slow query logs
```

### WebSocket Connection Issues

```bash
# Test WebSocket
wscat -c ws://localhost:5000/socket.io

# Check CORS headers
curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" http://localhost:5000
```

### Memory Leaks

```python
# Use memory profiler
pip install memory-profiler
python -m memory_profiler gateway.py
```

---

## Deployment Checklist

- [ ] All environment variables configured
- [ ] Database migrations run
- [ ] Cache (Redis) accessible
- [ ] TLS certificates valid
- [ ] API keys generated and distributed
- [ ] Logging configured
- [ ] Monitoring alerts set up
- [ ] Backup strategy implemented
- [ ] Disaster recovery plan documented
- [ ] Security scan passed
- [ ] Load testing completed
- [ ] User and admin dashboards tested
- [ ] Mobile app tested
- [ ] Rollback plan documented

---

## Support

For deployment assistance:
- Docs: https://docs.emergencyai.local
- Issue Tracker: https://github.com/emergencyai/gateway/issues
- Email: devops@emergencyai.local
- Slack: #emergency-gateway
