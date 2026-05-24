# AI-Based Network Intrusion Detection System (IDS)

## Overview

A production-grade, AI-powered Network Intrusion Detection System combining machine learning, signature-based detection, and anomaly detection to identify malicious network traffic in real-time.

## Key Features

### 🎯 Hybrid Detection System
- **Machine Learning Detection**: Random Forest classifier for anomaly detection
- **Signature-Based Detection**: Known attack pattern matching
- **Anomaly Detection**: Statistical anomaly detection for behavioral analysis

### 🛡️ Security & Encryption
- **JWT Authentication**: Secure user authentication with role-based access
- **AES-256 Encryption**: End-to-end encryption for sensitive logs and IP addresses
- **Role-Based Access Control**: Admin, Analyst, and User roles

### 📊 Real-Time Monitoring
- **Live Packet Capture**: Scapy-based packet sniffing and analysis
- **Real-Time Alerts**: Instant notifications for detected threats
- **Traffic Dashboard**: Comprehensive network traffic visualization

### 📈 Advanced Analytics
- **Interactive Charts**: Traffic statistics and alert visualization
- **Top IPs & Ports**: Identify suspicious sources
- **Prediction Statistics**: Track system accuracy and performance
- **Attack History**: Complete audit trail of all detected attacks

### 🔐 Database & Logging
- **Encrypted Audit Logs**: All sensitive data encrypted at rest
- **Persistent Storage**: SQLite/MySQL support
- **Log Retention Policies**: Configurable data retention
- **Search & Filter**: Advanced log search capabilities

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Frontend (React)                  │
│  Dashboard | Alerts | Logs | Traffic Monitoring    │
└──────────────────┬──────────────────────────────────┘
                   │ REST API (JWT Protected)
                   │
┌──────────────────▼──────────────────────────────────┐
│               Backend (Flask)                       │
│ ┌─────────────────────────────────────────────┐    │
│ │  Routes: Auth | Predict | Alerts | Traffic │    │
│ └──────────────┬────────────────┬─────────────┘    │
│                │                │                   │
│ ┌──────────────▼────┐  ┌────────▼──────────────┐   │
│ │   IDS Engine      │  │   Packet Capture      │   │
│ │ - Hybrid Detection│  │ - Real-time Sniffing │   │
│ │ - ML Prediction  │  │ - Feature Extraction │   │
│ │ - Sig. Matching  │  └───────────────────────┘   │
│ └──────────────┬────┘                              │
│                │                                    │
│ ┌──────────────▼────────────────────────────────┐  │
│ │   Database & Services                         │  │
│ │ - Predictions | Alerts | Logs | Statistics   │  │
│ │ - Encryption | Audit Trail                   │  │
│ └─────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Project Structure

```
CNS-main/
├── backend/                          # Python Flask Backend
│   ├── app.py                       # Main Flask application
│   ├── config.py                    # Configuration settings
│   ├── models/
│   │   └── __init__.py             # SQLAlchemy models (User, Prediction, Alert, Log)
│   ├── routes/
│   │   ├── auth_routes.py          # Authentication endpoints
│   │   ├── predict_routes.py       # Prediction endpoints
│   │   ├── alert_routes.py         # Alert management
│   │   ├── log_routes.py           # Encrypted logs
│   │   └── traffic_routes.py       # Traffic monitoring
│   ├── services/
│   │   ├── packet_capture.py       # Packet sniffing (Scapy)
│   │   ├── ids_engine.py           # Hybrid IDS logic
│   │   ├── prediction_service.py   # ML predictions
│   │   └── log_service.py          # Encrypted logging
│   ├── utils/
│   │   ├── encryption.py           # AES-256 encryption
│   │   └── validators.py           # Data validation & anomaly detection
│   ├── ml/
│   │   └── __init__.py             # ML model loading & feature extraction
│   ├── database/
│   │   └── __init__.py             # Database initialization
│   └── requirements.txt             # Python dependencies
│
├── frontend/                         # React Frontend
│   ├── src/
│   │   ├── App.jsx                 # Main app component
│   │   ├── index.jsx               # Entry point
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx       # Authentication
│   │   │   ├── DashboardPage.jsx   # Main dashboard
│   │   │   ├── AlertsPage.jsx      # Alert management
│   │   │   └── LogsPage.jsx        # Admin logs view
│   │   ├── components/
│   │   │   ├── Navbar.jsx          # Navigation
│   │   │   ├── Dashboard.jsx       # Dashboard component
│   │   │   ├── AlertCard.jsx       # Alert display
│   │   │   └── TrafficChart.jsx    # Charts (Chart.js)
│   │   ├── services/
│   │   │   ├── api.js              # Axios client
│   │   │   ├── authService.js      # Auth API calls
│   │   │   └── apiService.js       # Other API calls
│   │   ├── context/
│   │   │   └── AuthContext.jsx     # Auth state management
│   │   └── hooks/                  # Custom React hooks
│   ├── public/
│   │   └── index.html              # HTML template
│   ├── package.json                # Node dependencies
│   └── vite.config.js              # Vite configuration
│
├── setup.sh                         # Linux/Mac setup script
├── setup.bat                        # Windows setup script
├── requirements.txt                 # Backend dependencies
└── README.md                        # This file
```

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip & npm

### Windows Setup (Automated)
```bash
# Double-click setup.bat or run:
setup.bat
```

### Linux/Mac Setup (Automated)
```bash
bash setup.sh
```

### Manual Setup

#### Backend
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from backend.app import create_app; app = create_app(); print('DB initialized')"
```

#### Frontend
```bash
cd frontend
npm install
```

## Running the Application

### Terminal 1: Backend
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Run Flask development server
python -m flask run
# Or with Gunicorn for production:
gunicorn -w 4 backend.app:app
```

Backend will be available at: `http://localhost:5000`

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
# For production:
npm run build
npm run preview
```

Frontend will be available at: `http://localhost:5173`

## Default Credentials

```
Username: admin
Password: admin@123

Username: analyst
Password: analyst@123
```

**⚠️ Change these in production!**

## API Documentation

### Authentication Endpoints

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "user123",
  "email": "user@example.com",
  "password": "password123"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin@123"
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1Q...",
  "refresh_token": "eyJ0eXAiOiJKV1Q...",
  "user": {
    "id": 1,
    "username": "admin",
    "role": "admin"
  }
}
```

### Prediction Endpoints

#### Analyze Single Packet
```http
POST /api/predict/analyze
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "src_ip": "192.168.1.100",
  "dst_ip": "8.8.8.8",
  "src_port": 54321,
  "dst_port": 443,
  "protocol": "TCP",
  "packet_size": 512,
  "flags": "S"
}

Response:
{
  "prediction_id": 123,
  "result": {
    "is_malicious": false,
    "confidence": 0.95,
    "detection_type": "ml",
    "reasons": [],
    "severity": "low"
  }
}
```

#### Get Predictions
```http
GET /api/predict/predictions?limit=100&skip=0
Authorization: Bearer {access_token}
```

#### Get Statistics
```http
GET /api/predict/stats
Authorization: Bearer {access_token}
```

### Alert Endpoints

#### Get Alerts
```http
GET /api/alerts/?limit=100&skip=0&status=open
Authorization: Bearer {access_token}
```

#### Acknowledge Alert
```http
POST /api/alerts/{alert_id}/acknowledge
Authorization: Bearer {access_token}
```

#### Resolve Alert
```http
POST /api/alerts/{alert_id}/resolve
Authorization: Bearer {access_token}
```

### Traffic Endpoints

#### Start Capture
```http
POST /api/traffic/capture/start
Authorization: Bearer {access_token}
```

#### Stop Capture
```http
POST /api/traffic/capture/stop
Authorization: Bearer {access_token}
```

#### Get Traffic Stats
```http
GET /api/traffic/stats?days=7
Authorization: Bearer {access_token}
```

### Log Endpoints (Admin Only)

#### Get Logs
```http
GET /api/logs/?limit=100&skip=0&decrypt=true
Authorization: Bearer {admin_token}
```

## Configuration

### Environment Variables (.env)
```env
# Flask
FLASK_ENV=development
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Database
DATABASE_URL=sqlite:///ids_system.db

# Encryption
ENCRYPTION_KEY=32-character-encryption-key

# ML Model
MODEL_PATH=backend/ml/trained_model.pkl
FEATURE_COLUMNS=backend/ml/feature_columns.json

# Security
CONFIDENCE_THRESHOLD=0.6
```

### Database Configuration
```python
# Use SQLite (default)
DATABASE_URL=sqlite:///ids_system.db

# Or use MySQL
DATABASE_URL=mysql+pymysql://user:password@localhost/ids_db
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username VARCHAR UNIQUE NOT NULL,
  email VARCHAR UNIQUE NOT NULL,
  password_hash VARCHAR NOT NULL,
  role VARCHAR DEFAULT 'user',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP,
  last_login TIMESTAMP
);
```

### Predictions Table
```sql
CREATE TABLE predictions (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL,
  src_ip VARCHAR NOT NULL,
  dst_ip VARCHAR NOT NULL,
  src_port INTEGER,
  dst_port INTEGER,
  protocol VARCHAR,
  packet_size INTEGER,
  prediction VARCHAR,        -- 'BENIGN' or 'MALICIOUS'
  confidence FLOAT,
  detection_type VARCHAR,    -- 'ml', 'signature', 'hybrid'
  is_alert BOOLEAN,
  created_at TIMESTAMP,
  FOREIGN KEY(user_id) REFERENCES users(id)
);
```

### Alerts Table
```sql
CREATE TABLE alerts (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL,
  prediction_id INTEGER NOT NULL,
  alert_type VARCHAR,         -- 'intrusion', 'port_scan', 'dos'
  severity VARCHAR,           -- 'low', 'medium', 'high', 'critical'
  description TEXT,
  status VARCHAR DEFAULT 'open',  -- 'open', 'acknowledged', 'resolved'
  is_read BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP,
  acknowledged_at TIMESTAMP,
  FOREIGN KEY(user_id) REFERENCES users(id),
  FOREIGN KEY(prediction_id) REFERENCES predictions(id)
);
```

### Encrypted Logs Table
```sql
CREATE TABLE encrypted_logs (
  id INTEGER PRIMARY KEY,
  prediction_id INTEGER NOT NULL,
  encrypted_ip_info TEXT NOT NULL,      -- AES-256 encrypted
  encrypted_attack_type TEXT NOT NULL,  -- AES-256 encrypted
  encrypted_details TEXT NOT NULL,      -- AES-256 encrypted
  log_level VARCHAR DEFAULT 'INFO',
  created_at TIMESTAMP,
  FOREIGN KEY(prediction_id) REFERENCES predictions(id)
);
```

## Hybrid IDS Logic

The system uses three detection methods:

### 1. Signature-Based Detection
- Port scan detection (10+ unique ports within 60s)
- Suspicious TCP flag combinations
- Known attack port/protocol combinations

### 2. ML-Based Detection
- Random Forest classifier
- Feature extraction from packets
- Confidence scoring (0.0-1.0)

### 3. Anomaly Detection
- High packet rate detection (DoS)
- Large packet size detection
- Rapid connection attempts
- Behavioral analysis

Results are combined with weighted scoring:
- Both signature & ML positive = High confidence
- One positive = Medium confidence
- Behavioral anomaly = Low-medium confidence

## Encryption Details

### AES-256 with Fernet
- Algorithm: Fernet (symmetric encryption)
- Key Derivation: PBKDF2 with SHA-256
- Iterations: 100,000
- Encrypted Fields:
  - IP addresses (source & destination)
  - Attack types
  - Log details
  - Full audit trail

### Decryption
- Only admins can decrypt
- On-demand decryption
- Audit trail of access

## Machine Learning Model

### Training Data Requirements
- Features: 17 network features
- Labels: 2 classes (BENIGN, MALICIOUS)
- Algorithm: Random Forest

### Features
1. Packet size
2. Source port
3. Destination port
4. Protocol type (TCP/UDP/ICMP)
5. Packet rate
6. Packet entropy
7. IP hash values
8. TCP flags
9. Connection duration
10. Packets sent/received
11. Bytes sent/received

### To Use Trained Model
Place your trained model at: `backend/ml/trained_model.pkl`
Place feature columns at: `backend/ml/feature_columns.json`

```json
// feature_columns.json format
{
  "features": [
    "packet_size",
    "src_port",
    "dst_port",
    ...
  ]
}
```

## Testing

### Unit Tests
```bash
pytest backend/
pytest --cov=backend  # With coverage
```

### API Testing
```bash
# Test with curl
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin@123"}'

# Or use the frontend interface
```

## Performance Optimization

### Packet Processing
- Async packet processing
- Batch predictions (up to 100 packets)
- Configurable buffer size (default: 1000)

### Database
- Indexed frequently queried columns (IP, timestamp)
- Connection pooling
- Log retention cleanup (configurable)

### Frontend
- React Router for client-side routing
- Lazy loading of components
- Auto-refresh every 5 seconds

## Security Best Practices

1. **Change Default Credentials** - Modify admin password immediately
2. **Use HTTPS in Production** - Enable SSL/TLS
3. **Rotate Encryption Keys** - Periodically change ENCRYPTION_KEY
4. **Secure Database** - Use strong MySQL passwords
5. **Network Segmentation** - Run IDS on isolated network segment
6. **Regular Backups** - Backup encrypted logs daily
7. **Update Dependencies** - Keep packages updated
8. **Access Control** - Use strong JWT tokens
9. **Audit Logging** - Monitor admin access
10. **Firewall Rules** - Restrict API access

## Troubleshooting

### Backend Not Starting
```bash
# Check if port 5000 is in use
lsof -i :5000  # Linux/Mac
netstat -ano | findstr :5000  # Windows

# Try different port
flask run --port 5001
```

### Frontend Build Issues
```bash
# Clear node modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Clear cache
npm cache clean --force
npm run dev
```

### Database Errors
```bash
# Reset database (WARNING: Clears all data)
python -c "
from backend.app import create_app
from backend.database import reset_database
app = create_app()
reset_database(app)
"
```

### Packet Capture Issues
- Running without admin/root privileges
- Network interface name incorrect
- Scapy not installed properly

```bash
# Linux: Run with sudo
sudo python -m flask run

# Or install Npcap on Windows for better support
```

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support & Documentation

- **API Docs**: See API_DOCUMENTATION.md
- **Deployment**: See DEPLOYMENT.md
- **Issues**: GitHub Issues
- **Email**: support@ids-system.local

## Authors

- AI Security Team
- Built with Flask, React, and Machine Learning

## Version History

- **v1.0.0** (Current) - Initial Release
  - Hybrid IDS system
  - JWT authentication
  - AES-256 encryption
  - Real-time monitoring
  - Dashboard & alerts

---

**Last Updated**: 2024
**Status**: Production Ready
