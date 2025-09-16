# Deployment Guide

This guide covers deploying the Payments API in various environments, from development to production.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Environment Setup](#environment-setup)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Monitoring and Maintenance](#monitoring-and-maintenance)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **CPU**: 1 vCPU minimum, 2 vCPU recommended for production
- **RAM**: 512MB minimum, 1GB recommended for production
- **Storage**: 10GB minimum for logs and temporary files
- **Network**: Outbound HTTPS access for MercadoPago API calls

### Software Requirements

- Docker 20.10+
- Docker Compose 2.0+
- Git (for source deployment)

## Environment Setup

### 1. Environment Variables

Create a `.env` file with the following variables:

```env
# MercadoPago Configuration
MP_ACCESS_TOKEN=your_mercadopago_access_token_here

# Bot Service Configuration
BOT_SERVICE_URL=http://your-bot-service-url:port

# Application Configuration
LOG_LEVEL=INFO
PYTHONPATH=/app

# Optional: Database Configuration (if using database)
DATABASE_URL=postgresql://user:password@host:port/database

# Optional: Redis Configuration (if using Redis)
REDIS_URL=redis://host:port/database
```

### 2. MercadoPago Configuration

1. **Create MercadoPago Account**:
   - Sign up at [mercadopago.com](https://mercadopago.com)
   - Complete business verification

2. **Generate Access Token**:
   - Go to [Developers](https://www.mercadopago.com.ar/developers)
   - Create a new application
   - Copy the access token

3. **Configure Webhooks**:
   - Set webhook URL: `https://your-domain.com/mp/webhook`
   - Select events: `merchant_order`
   - Test webhook delivery

### 3. Bot Service Integration

Ensure your bot service is accessible and has the following endpoints:

- `GET /orders/?external_reference={reference}`: Get order by external reference
- `PUT /orders/{order_id}`: Update order status

## Docker Deployment

### Development Environment

1. **Clone Repository**:
   ```bash
   git clone <repository-url>
   cd payments-api
   ```

2. **Configure Environment**:
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Build and Run**:
   ```bash
   docker-compose up --build
   ```

4. **Verify Deployment**:
   ```bash
   curl http://localhost:8005/health
   ```

### Production Environment

1. **Create Production Docker Compose**:
   ```yaml
   # docker-compose.prod.yml
   version: '3.8'
   
   services:
     payments-api:
       build:
         context: .
         dockerfile: Dockerfile
       env_file:
         - .env.prod
       environment:
         - LOG_LEVEL=INFO
         - PYTHONPATH=/app
       ports:
         - "8005:8000"
       restart: unless-stopped
       healthcheck:
         test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
         interval: 30s
         timeout: 10s
         retries: 3
         start_period: 40s
       logging:
         driver: "json-file"
         options:
           max-size: "10m"
           max-file: "3"
   ```

2. **Deploy**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

## Production Deployment

### Cloud Deployment Options

#### AWS ECS

1. **Create ECS Cluster**:
   ```bash
   aws ecs create-cluster --cluster-name payments-api
   ```

2. **Create Task Definition**:
   ```json
   {
     "family": "payments-api",
     "networkMode": "awsvpc",
     "requiresCompatibilities": ["FARGATE"],
     "cpu": "256",
     "memory": "512",
     "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
     "containerDefinitions": [
       {
         "name": "payments-api",
         "image": "your-account.dkr.ecr.region.amazonaws.com/payments-api:latest",
         "portMappings": [
           {
             "containerPort": 8000,
             "protocol": "tcp"
           }
         ],
         "environment": [
           {
             "name": "MP_ACCESS_TOKEN",
             "value": "your-token"
           }
         ],
         "logConfiguration": {
           "logDriver": "awslogs",
           "options": {
             "awslogs-group": "/ecs/payments-api",
             "awslogs-region": "us-east-1",
             "awslogs-stream-prefix": "ecs"
           }
         }
       }
     ]
   }
   ```

3. **Create Service**:
   ```bash
   aws ecs create-service \
     --cluster payments-api \
     --service-name payments-api-service \
     --task-definition payments-api:1 \
     --desired-count 2 \
     --launch-type FARGATE \
     --network-configuration "awsvpcConfiguration={subnets=[subnet-12345],securityGroups=[sg-12345],assignPublicIp=ENABLED}"
   ```

#### Google Cloud Run

1. **Build and Push Image**:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT-ID/payments-api
   ```

2. **Deploy Service**:
   ```bash
   gcloud run deploy payments-api \
     --image gcr.io/PROJECT-ID/payments-api \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars MP_ACCESS_TOKEN=your-token
   ```

#### Azure Container Instances

1. **Create Resource Group**:
   ```bash
   az group create --name payments-api-rg --location eastus
   ```

2. **Deploy Container**:
   ```bash
   az container create \
     --resource-group payments-api-rg \
     --name payments-api \
     --image your-registry.azurecr.io/payments-api:latest \
     --dns-name-label payments-api \
     --ports 8000 \
     --environment-variables MP_ACCESS_TOKEN=your-token
   ```

### Load Balancer Configuration

#### Nginx Configuration

```nginx
upstream payments_api {
    server payments-api-1:8000;
    server payments-api-2:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://payments_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /health {
        proxy_pass http://payments_api/health;
        access_log off;
    }
}
```

#### HAProxy Configuration

```haproxy
global
    daemon
    maxconn 4096

defaults
    mode http
    timeout connect 5000ms
    timeout client 50000ms
    timeout server 50000ms

frontend payments_frontend
    bind *:80
    default_backend payments_backend

backend payments_backend
    balance roundrobin
    option httpchk GET /health
    server payments-api-1 payments-api-1:8000 check
    server payments-api-2 payments-api-2:8000 check
```

### SSL/TLS Configuration

#### Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

#### Cloudflare SSL

1. Add your domain to Cloudflare
2. Set SSL/TLS encryption mode to "Full (strict)"
3. Enable "Always Use HTTPS"

## Monitoring and Maintenance

### Health Monitoring

#### Application Health Checks

```bash
# Basic health check
curl -f http://your-domain.com/health

# Detailed health check script
#!/bin/bash
HEALTH_URL="http://your-domain.com/health"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" $HEALTH_URL)

if [ $RESPONSE -eq 200 ]; then
    echo "Service is healthy"
    exit 0
else
    echo "Service is unhealthy (HTTP $RESPONSE)"
    exit 1
fi
```

#### Docker Health Checks

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1
```

### Logging

#### Log Aggregation

**ELK Stack Setup**:

```yaml
# docker-compose.logging.yml
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.15.0
    environment:
      - discovery.type=single-node
    ports:
      - "9200:9200"

  logstash:
    image: docker.elastic.co/logstash/logstash:7.15.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf
    ports:
      - "5044:5044"

  kibana:
    image: docker.elastic.co/kibana/kibana:7.15.0
    ports:
      - "5601:5601"
```

**Logstash Configuration**:

```ruby
# logstash.conf
input {
  beats {
    port => 5044
  }
}

filter {
  if [fields][service] == "payments-api" {
    grok {
      match => { "message" => "%{TIMESTAMP_ISO8601:timestamp} %{LOGLEVEL:level} %{GREEDYDATA:message}" }
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
  }
}
```

#### Log Rotation

```bash
# /etc/logrotate.d/payments-api
/var/log/payments-api/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 root root
    postrotate
        docker kill -s USR1 payments-api
    endscript
}
```

### Performance Monitoring

#### Prometheus Metrics

```python
# Add to main.py
from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
    REQUEST_DURATION.observe(duration)
    
    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

#### Grafana Dashboard

Create a Grafana dashboard with:
- Request rate
- Response time
- Error rate
- Webhook processing time
- System resources

### Backup and Recovery

#### Database Backup (if using database)

```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump $DATABASE_URL > backup_$DATE.sql
aws s3 cp backup_$DATE.sql s3://your-backup-bucket/
```

#### Configuration Backup

```bash
#!/bin/bash
# config-backup.sh
tar -czf config-backup-$(date +%Y%m%d).tar.gz .env docker-compose.yml
aws s3 cp config-backup-$(date +%Y%m%d).tar.gz s3://your-backup-bucket/
```

## Troubleshooting

### Common Issues

#### 1. Webhook Not Received

**Symptoms**: MercadoPago webhooks not reaching the API

**Diagnosis**:
```bash
# Check if service is accessible
curl -I https://your-domain.com/mp/webhook

# Check webhook configuration in MercadoPago
# Verify webhook URL in MercadoPago dashboard
```

**Solutions**:
- Verify webhook URL is publicly accessible
- Check firewall rules
- Ensure SSL certificate is valid
- Test with ngrok for local development

#### 2. Payment Status Not Updating

**Symptoms**: Payments approved but order status not updated

**Diagnosis**:
```bash
# Check logs
docker logs payments-api

# Test bot service connectivity
curl -f $BOT_SERVICE_URL/health
```

**Solutions**:
- Verify bot service URL configuration
- Check network connectivity between services
- Verify order exists with correct external reference
- Check bot service API endpoints

#### 3. High Memory Usage

**Symptoms**: Container running out of memory

**Diagnosis**:
```bash
# Check memory usage
docker stats payments-api

# Check for memory leaks
docker exec payments-api ps aux
```

**Solutions**:
- Increase container memory limits
- Optimize application code
- Implement connection pooling
- Add memory monitoring

#### 4. Slow Response Times

**Symptoms**: API responses taking too long

**Diagnosis**:
```bash
# Check response times
curl -w "@curl-format.txt" -o /dev/null -s http://your-domain.com/health

# Monitor system resources
htop
```

**Solutions**:
- Scale horizontally with load balancer
- Optimize database queries
- Implement caching
- Use CDN for static content

### Debug Mode

Enable debug logging:

```env
LOG_LEVEL=DEBUG
```

### Log Analysis

```bash
# Search for errors
docker logs payments-api 2>&1 | grep ERROR

# Monitor webhook processing
docker logs payments-api 2>&1 | grep webhook

# Check performance
docker logs payments-api 2>&1 | grep "processing time"
```

### Performance Tuning

#### Container Optimization

```dockerfile
# Multi-stage build for smaller image
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Application Optimization

```python
# Connection pooling
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)
session.mount("https://", adapter)
```

## Security Considerations

### Webhook Security

1. **Signature Verification**: Implement webhook signature verification
2. **IP Whitelisting**: Whitelist MercadoPago IP addresses
3. **Rate Limiting**: Implement rate limiting for webhook endpoints
4. **HTTPS Only**: Use HTTPS for all webhook endpoints

### Container Security

1. **Non-root User**: Run containers as non-root user
2. **Image Scanning**: Scan container images for vulnerabilities
3. **Secrets Management**: Use proper secrets management
4. **Network Policies**: Implement network segmentation

### Application Security

1. **Input Validation**: Validate all input data
2. **Error Handling**: Don't expose sensitive information in errors
3. **Logging**: Avoid logging sensitive data
4. **Dependencies**: Keep dependencies updated

## Scaling

### Horizontal Scaling

```yaml
# docker-compose.scale.yml
version: '3.8'

services:
  payments-api:
    build: .
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
        reservations:
          cpus: '0.25'
          memory: 256M
```

### Load Testing

```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Run load test
ab -n 1000 -c 10 http://your-domain.com/health

# Install wrk for more advanced testing
sudo apt-get install wrk

# Run advanced load test
wrk -t12 -c400 -d30s http://your-domain.com/health
```

This deployment guide provides comprehensive instructions for deploying the Payments API in various environments. Follow the sections relevant to your deployment needs and adjust configurations as necessary for your specific environment.
