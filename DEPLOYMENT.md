# Farm AI - Deployment Guide

## Table of Contents
1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Docker Deployment](#docker-deployment)
3. [Production Configuration](#production-configuration)
4. [Database Setup](#database-setup)
5. [Monitoring & Logging](#monitoring--logging)
6. [Security](#security)
7. [Troubleshooting](#troubleshooting)

---

## Pre-Deployment Checklist

Before deploying to production, ensure:

- [ ] All tests pass (`pytest`)
- [ ] Environment variables configured (`.env`)
- [ ] Database credentials are secure
- [ ] API keys (OpenAI, Telegram) are set
- [ ] Database backup strategy in place
- [ ] Monitoring/logging configured
- [ ] Rate limiting enabled
- [ ] HTTPS/SSL configured
- [ ] Firewall rules configured
- [ ] Health checks set up

---

## Docker Deployment

### Using Docker Compose (Recommended)

**1. Clone Repository**
```bash
git clone <repository-url>
cd AIFarm
```

**2. Configure Environment**
```bash
cp .env.example .env
# Edit .env with production values
nano .env
```

**3. Build Images**
```bash
docker-compose build
```

**4. Start Services**
```bash
# Start in background
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f postgres
```

**5. Create Database Tables**
```bash
# If using automatic migrations
docker-compose exec backend python -m alembic upgrade head

# Or manually
docker-compose exec backend python init_db.py
```

**6. Test Deployment**
```bash
# Test API
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

### Docker Build Details

**Backend Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile**
```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

CMD ["npm", "start"]
```

---

## Production Configuration

### Environment Variables

**Critical Variables:**
```env
# Database
DATABASE_URL=postgresql://user:secure_password@db.example.com/farm_ai
DB_HOST=db.example.com
DB_PORT=5432

# Security
DEBUG=False
ENVIRONMENT=production
SECRET_KEY=generate-a-random-secure-key

# API Keys
OPENAI_API_KEY=sk-your-production-key
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id

# Frontend
NEXT_PUBLIC_API_URL=https://api.farm-ai.example.com

# Logging
LOG_LEVEL=WARNING
LOG_FILE=/var/log/farm_ai/app.log
```

### Security Environment

**1. Use Strong Passwords**
```bash
# Generate secure password
openssl rand -base64 32
```

**2. Use Secrets Management**
```bash
# AWS Secrets Manager
aws secretsmanager create-secret \
  --name farm-ai-db-password \
  --secret-string $(openssl rand -base64 32)

# Use in docker-compose
environment:
  DB_PASSWORD: "{{resolve:secretsmanager:farm-ai-db-password}}"
```

**3. Network Security**
```yaml
# docker-compose.yml
services:
  postgres:
    networks:
      - internal
  backend:
    networks:
      - internal
      - public
  frontend:
    networks:
      - public

networks:
  internal:
    driver: bridge
    driver_opts:
      com.docker.network.bridge.name: br_internal
  public:
    driver: bridge
```

---

## Database Setup

### PostgreSQL Production Configuration

**1. Create Production Database**
```sql
-- Connect as postgres user
CREATE DATABASE farm_ai_prod;
CREATE USER farm_ai_user WITH PASSWORD 'secure_password_here';

GRANT ALL PRIVILEGES ON DATABASE farm_ai_prod TO farm_ai_user;

-- Additional security
ALTER USER farm_ai_user WITH CREATEROLE;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_user;
```

**2. Enable PostgreSQL Extensions**
```sql
\c farm_ai_prod
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
```

**3. Configure PostgreSQL for Performance**
```ini
# /etc/postgresql/16/main/postgresql.conf

# Memory
shared_buffers = 256MB
work_mem = 64MB
maintenance_work_mem = 128MB

# Connections
max_connections = 200
max_prepared_transactions = 50

# WAL
wal_level = replica
max_wal_senders = 3
max_replication_slots = 3

# Logging
log_statement = 'mod'
log_duration = on
log_min_duration_statement = 1000
log_checkpoints = on
```

**4. Backup Strategy**
```bash
#!/bin/bash
# backup_db.sh

BACKUP_DIR="/backups/postgres"
DB_NAME="farm_ai_prod"
DATE=$(date +%Y%m%d_%H%M%S)

# Daily backup
pg_dump -h localhost -U farm_ai_user $DB_NAME | \
  gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Keep only last 30 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete

# Upload to S3 (optional)
aws s3 cp $BACKUP_DIR/backup_$DATE.sql.gz \
  s3://farm-ai-backups/

echo "Backup completed: $BACKUP_DIR/backup_$DATE.sql.gz"
```

**5. Schedule Backups**
```bash
# Add to crontab
0 2 * * * /usr/local/bin/backup_db.sh >> /var/log/backup.log 2>&1
```

---

## Monitoring & Logging

### Application Logging

**Log Configuration**
```python
# config.py
import logging
from logging.handlers import RotatingFileHandler

LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# File handler
log_dir = Path('/var/log/farm_ai')
log_dir.mkdir(exist_ok=True)

file_handler = RotatingFileHandler(
    str(log_dir / 'app.log'),
    maxBytes=10485760,  # 10MB
    backupCount=10
)
file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
```

### Docker Logging

**Configure Log Rotation**
```yaml
# docker-compose.yml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### Prometheus Monitoring (Optional)

**Add Prometheus Endpoint**
```python
from prometheus_client import Counter, Histogram
from fastapi.middleware import Middleware
from prometheus_fastapi_instrumentator import Instrumentator

# Metrics
request_count = Counter(
    'farm_api_requests_total',
    'Total API requests'
)

request_duration = Histogram(
    'farm_api_request_duration_seconds',
    'API request duration'
)

# Add instrumentation
if not settings.debug:
    Instrumentator().instrument(app).expose(app)
```

### Health Check Monitoring

**Setup Monitor**
```bash
#!/bin/bash
# health_check.sh

HEALTH_URL="http://localhost:8000/health"
TIMEOUT=5

response=$(curl -s -w "\n%{http_code}" --max-time $TIMEOUT $HEALTH_URL)
http_code=$(echo "$response" | tail -n1)

if [ "$http_code" != "200" ]; then
  echo "Health check failed: $http_code"
  # Restart service
  systemctl restart farm_ai_backend
  # Alert team
  curl -X POST -H 'Content-type: application/json' \
    --data '{"text":"Farm AI backend health check failed"}' \
    YOUR_SLACK_WEBHOOK
fi
```

---

## Security

### HTTPS/SSL

**Using Let's Encrypt with Nginx**
```nginx
server {
    listen 443 ssl http2;
    server_name api.farm-ai.example.com;

    ssl_certificate /etc/letsencrypt/live/api.farm-ai.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.farm-ai.example.com/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;

    location / {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Rate Limiting

**Implement Rate Limiting**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/v1/farms/")
@limiter.limit("100/minute")
async def get_farms(request: Request):
    # ...
```

### API Authentication

**Implement JWT**
```python
from fastapi.security import HTTPBearer
from jose import JWTError, jwt

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthCredentials):
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        return payload
    except JWTError:
        raise HTTPException(status_code=403, detail="Invalid token")

@app.get("/api/v1/farms/")
async def get_farms(
    current_user = Depends(verify_token)
):
    # ...
```

---

## Troubleshooting

### Common Issues

**1. Database Connection Failed**
```
Error: could not connect to server: Connection refused

Solution:
- Check PostgreSQL is running: systemctl status postgres
- Check credentials: psql -h host -U user -d database
- Check network: ping database host
```

**2. Out of Memory**
```
Error: Container exited with code 137

Solution:
- Increase Docker memory limit
- Optimize queries
- Check for memory leaks
- Scale horizontally
```

**3. API Timeout**
```
Error: 504 Gateway Timeout

Solution:
- Increase timeout: proxy_read_timeout 60s;
- Check slow queries: EXPLAIN ANALYZE
- Scale backend instances
- Optimize indexes
```

**4. High Disk Usage**
```
Solution:
- Rotate logs: logrotate
- Archive old data
- Clean temporary files
- Check backup size
```

### Performance Tuning

**Database Indexes**
```sql
-- Create indexes on frequently queried columns
CREATE INDEX idx_farm_name ON farms(name);
CREATE INDEX idx_sensor_farm_id ON sensor_logs(farm_id);
CREATE INDEX idx_sensor_created_at ON sensor_logs(created_at DESC);

-- Analyze performance
EXPLAIN ANALYZE SELECT * FROM sensor_logs WHERE farm_id = 1;
```

**Query Optimization**
```python
# Use select_from for better performance
from sqlalchemy import select
query = select(SensorLog).where(SensorLog.farm_id == farm_id)
```

### Scaling

**Horizontal Scaling**
```yaml
# docker-compose.prod.yml
services:
  backend:
    deploy:
      replicas: 3
  
  postgres:
    image: postgres:16
    environment:
      # Replication settings
      POSTGRES_REPLICATION_MODE: master
```

**Load Balancer**
```nginx
upstream backend {
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend;
        proxy_set_header Host $host;
    }
}
```

---

## Rollback Procedure

```bash
# Keep previous versions tagged
docker tag farm_ai_backend:latest farm_ai_backend:v1.0.1

# Rollback if needed
docker-compose down
docker-compose up farm_ai_backend:previous_version -d
```

---

## Support & Maintenance

For issues and support:
- Check logs: `docker-compose logs -f service_name`
- Test API: `curl -v http://localhost:8000/health`
- Check database: `docker-compose exec postgres psql -U farm_ai_user -d farm_ai`

---

**Version:** 1.0.0  
**Last Updated:** May 18, 2026
