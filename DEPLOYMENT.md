# Deployment Guide - IDS System

## Prerequisites

- Linux/Windows Server 2016+
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+ or MySQL 5.7+ (for production)
- Nginx or Apache (for reverse proxy)
- SSL/TLS certificate

## Production Environment Setup

### 1. Server Configuration

#### Ubuntu/Debian

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y python3 python3-pip python3-venv
sudo apt-get install -y nodejs npm
sudo apt-get install -y postgresql postgresql-contrib
sudo apt-get install -y nginx supervisor
sudo apt-get install -y certbot python3-certbot-nginx

# Install Scapy dependencies
sudo apt-get install -y libpcap-dev
```

#### CentOS/RHEL

```bash
# Update system
sudo yum update -y

# Install dependencies
sudo yum install -y python3 python3-pip
sudo yum install -y nodejs npm
sudo yum install -y postgresql-server postgresql-contrib
sudo yum install -y nginx supervisor
sudo yum install -y libpcap-devel

# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2. Database Setup

#### PostgreSQL

```bash
# Create database
sudo -u postgres createdb ids_system
sudo -u postgres createuser ids_user
sudo -u postgres psql -c "ALTER USER ids_user WITH PASSWORD 'secure_password';"

# Grant privileges
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE ids_system TO ids_user;"

# Test connection
psql -U ids_user -d ids_system -h localhost
```

#### Update Configuration

```env
# .env file
DATABASE_URL=postgresql://ids_user:secure_password@localhost:5432/ids_system
```

### 3. Application Deployment

```bash
# Create application directory
sudo mkdir -p /var/www/ids-system
cd /var/www/ids-system

# Clone/upload repository
sudo git clone <repo-url> .
# Or upload files

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Frontend setup
cd frontend
npm ci  # Use clean install for production
npm run build
cd ..

# Initialize database
python -c "from backend.app import create_app; app = create_app('production')"

# Set permissions
sudo chown -R www-data:www-data /var/www/ids-system
```

### 4. Supervisor Configuration

Create `/etc/supervisor/conf.d/ids-system.conf`:

```ini
[program:ids-system-backend]
directory=/var/www/ids-system
command=/var/www/ids-system/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 backend.app:app
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/ids-system/backend.log
stdout_logfile=/var/log/ids-system/backend.log
environment=FLASK_ENV=production

[program:ids-system-packet-capture]
directory=/var/www/ids-system
command=/var/www/ids-system/venv/bin/python backend/services/packet_capture.py
user=root
autostart=true
autorestart=true
stderr_logfile=/var/log/ids-system/capture.log
stdout_logfile=/var/log/ids-system/capture.log
environment=FLASK_ENV=production
```

Start supervisor:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start ids-system-backend
sudo supervisorctl start ids-system-packet-capture
```

### 5. Nginx Configuration

Create `/etc/nginx/sites-available/ids-system`:

```nginx
upstream ids_backend {
    server 127.0.0.1:5000;
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name ids.example.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS configuration
server {
    listen 443 ssl http2;
    server_name ids.example.com;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/ids.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/ids.example.com/privkey.pem;
    
    # SSL settings
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Frontend static files
    location / {
        root /var/www/ids-system/frontend/dist;
        try_files $uri $uri/ /index.html;
        expires 24h;
        add_header Cache-Control "public, immutable";
    }

    # API proxy
    location /api/ {
        proxy_pass http://ids_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for long-running requests
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # Disable buffering for real-time features
        proxy_buffering off;
    }

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css text/javascript application/json application/javascript;
    gzip_min_length 1000;
}
```

Enable and test:

```bash
sudo ln -s /etc/nginx/sites-available/ids-system /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 6. SSL Certificate

Using Let's Encrypt:

```bash
sudo certbot certonly --standalone -d ids.example.com
sudo certbot renew --dry-run  # Test auto-renewal
```

### 7. Environment Configuration

Production `.env` file:

```env
# Flask
FLASK_ENV=production
SECRET_KEY=<generate-secure-random-key>
JWT_SECRET_KEY=<generate-secure-random-key>

# Database (PostgreSQL)
DATABASE_URL=postgresql://ids_user:password@localhost:5432/ids_system

# Encryption
ENCRYPTION_KEY=<generate-32-char-random-key>

# Models
MODEL_PATH=/var/www/ids-system/backend/ml/trained_model.pkl
FEATURE_COLUMNS=/var/www/ids-system/backend/ml/feature_columns.json

# Security
CONFIDENCE_THRESHOLD=0.7
ALERT_RETENTION_DAYS=90
LOG_RETENTION_DAYS=180

# CORS settings
ALLOWED_ORIGINS=https://ids.example.com

# Packet Capture
PACKET_INTERFACE=eth0
```

### 8. Logging and Monitoring

Configure logging:

```bash
# Create log directory
sudo mkdir -p /var/log/ids-system
sudo chown www-data:www-data /var/log/ids-system

# Logrotate configuration (/etc/logrotate.d/ids-system)
/var/log/ids-system/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        supervisorctl restart ids-system-backend > /dev/null
    endscript
}
```

### 9. Backup Strategy

```bash
#!/bin/bash
# /usr/local/bin/backup-ids-system.sh

BACKUP_DIR="/backups/ids-system"
DB_NAME="ids_system"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup database
pg_dump -U ids_user $DB_NAME | gzip > $BACKUP_DIR/database_$DATE.sql.gz

# Backup encrypted logs
tar czf $BACKUP_DIR/logs_$DATE.tar.gz /var/log/ids-system/

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

Schedule with cron:

```bash
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-ids-system.sh
```

### 10. Monitoring and Health Checks

```bash
# Check service status
sudo supervisorctl status

# Monitor logs
tail -f /var/log/ids-system/backend.log

# Health check endpoint
curl -s https://ids.example.com/api/health | jq .
```

### 11. Performance Tuning

#### Gunicorn Workers
```python
# Number of workers = (2 × CPU cores) + 1
# For 4-core server: 9 workers
gunicorn -w 9 backend.app:app
```

#### Database Connection Pool
```python
# In config.py
SQLALCHEMY_ENGINE_OPTIONS = {
    "pool_size": 10,
    "pool_recycle": 3600,
    "pool_pre_ping": True,
    "max_overflow": 20
}
```

### 12. Security Hardening

```bash
# Firewall rules
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# Fail2Ban for DDoS protection
sudo apt-get install fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# File permissions
sudo chmod 600 /var/www/ids-system/.env
sudo chmod 755 /var/www/ids-system
```

### 13. Scaling Configuration

For high-traffic environments:

#### Load Balancing
```nginx
upstream ids_backend {
    server 127.0.0.1:5001 weight=3;
    server 127.0.0.1:5002 weight=3;
    server 127.0.0.1:5003 weight=3;
    server 127.0.0.1:5004 weight=1;  # Reserve capacity
}
```

#### Redis Caching (Optional)
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/api/traffic/stats')
@cache.cached(timeout=300)
def get_stats():
    ...
```

### 14. Docker Deployment (Optional)

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpcap-dev \
    nodejs \
    npm

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Build frontend
WORKDIR /app/frontend
RUN npm ci && npm run build

# Back to root
WORKDIR /app

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "backend.app:app"]
```

Deploy with Docker Compose:

```yaml
# docker-compose.yml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_USER: ids_user
      POSTGRES_PASSWORD: secure_password
      POSTGRES_DB: ids_system
    volumes:
      - postgres_data:/var/lib/postgresql/data

  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      DATABASE_URL: postgresql://ids_user:password@db:5432/ids_system
    depends_on:
      - db

volumes:
  postgres_data:
```

## Maintenance

### Regular Updates
```bash
# Update system packages
sudo apt-get update && sudo apt-get upgrade -y

# Update Python packages
source /var/www/ids-system/venv/bin/activate
pip install --upgrade -r requirements.txt

# Update frontend dependencies
cd /var/www/ids-system/frontend
npm update
npm run build
cd ..

# Restart services
sudo supervisorctl restart all
```

### Database Maintenance
```bash
# Cleanup old logs
python -c "
from backend.app import create_app
from backend.services import get_log_service
app = create_app()
with app.app_context():
    get_log_service().cleanup_old_logs(retention_days=90)
"

# Database optimization
sudo -u postgres vacuumdb -d ids_system
sudo -u postgres reindexdb -d ids_system
```

## Troubleshooting

### Check service status
```bash
sudo supervisorctl status
sudo systemctl status nginx
```

### Review logs
```bash
tail -f /var/log/ids-system/backend.log
tail -f /var/log/nginx/error.log
journalctl -u supervisor -f
```

### Database connection issues
```bash
psql -U ids_user -h localhost -d ids_system
```

---

For additional support, refer to README.md or submit issues.
