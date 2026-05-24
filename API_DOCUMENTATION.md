# API Documentation - IDS System

## Base URL
```
http://localhost:5000/api
```

All endpoints require JWT authentication unless otherwise noted.

## Authentication

### Headers
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

---

## 1. Authentication Endpoints

### POST /auth/register
Register a new user account.

**Request:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePassword123!"
}
```

**Response (201):**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 2,
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00"
  }
}
```

**Errors:**
- 400: Missing required fields
- 400: Username already exists
- 400: Email already exists

---

### POST /auth/login
Authenticate user and get JWT tokens.

**Request:**
```json
{
  "username": "admin",
  "password": "admin@123"
}
```

**Response (200):**
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@cns-ids.local",
    "role": "admin",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00",
    "last_login": "2024-01-15T10:30:00"
  }
}
```

**Errors:**
- 400: Missing username or password
- 401: Invalid credentials
- 403: User account is disabled

---

### GET /auth/me
Get current authenticated user information.

**Response (200):**
```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@cns-ids.local",
  "role": "admin",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "last_login": "2024-01-15T10:30:00"
}
```

**Errors:**
- 401: Unauthorized
- 404: User not found

---

### POST /auth/change-password
Change user password.

**Request:**
```json
{
  "old_password": "admin@123",
  "new_password": "NewPassword456!"
}
```

**Response (200):**
```json
{
  "message": "Password changed successfully"
}
```

**Errors:**
- 401: Invalid current password
- 400: Missing required fields

---

### POST /auth/refresh
Refresh access token using refresh token.

**Headers:**
```
Authorization: Bearer {refresh_token}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

## 2. Prediction & Detection Endpoints

### POST /predict/analyze
Analyze a single packet and get prediction.

**Request:**
```json
{
  "src_ip": "192.168.1.100",
  "dst_ip": "8.8.8.8",
  "src_port": 54321,
  "dst_port": 443,
  "protocol": "TCP",
  "packet_size": 512,
  "flags": "S"
}
```

**Response (200):**
```json
{
  "prediction_id": 156,
  "result": {
    "is_malicious": false,
    "confidence": 0.9532,
    "detection_type": "ml",
    "reasons": [],
    "severity": "low",
    "metadata": {}
  },
  "packet_info": {
    "src_ip": "192.168.1.100",
    "dst_ip": "8.8.8.8",
    "src_port": 54321,
    "dst_port": 443,
    "protocol": "TCP",
    "packet_size": 512
  }
}
```

**Errors:**
- 400: Invalid packet data
- 401: Unauthorized

---

### POST /predict/batch
Analyze multiple packets at once (max 100).

**Request:**
```json
{
  "packets": [
    {
      "src_ip": "192.168.1.100",
      "dst_ip": "8.8.8.8",
      "src_port": 54321,
      "dst_port": 443,
      "protocol": "TCP",
      "packet_size": 512
    },
    {
      "src_ip": "192.168.1.101",
      "dst_ip": "1.1.1.1",
      "src_port": 12345,
      "dst_port": 22,
      "protocol": "TCP",
      "packet_size": 256
    }
  ]
}
```

**Response (200):**
```json
{
  "total": 2,
  "processed": 2,
  "results": [
    { "prediction_id": 157, "result": {...} },
    { "prediction_id": 158, "result": {...} }
  ]
}
```

---

### GET /predict/predictions
Get user's predictions.

**Query Parameters:**
- `limit` (int, default=100): Maximum results
- `skip` (int, default=0): Number to skip

**Response (200):**
```json
{
  "count": 10,
  "predictions": [
    {
      "id": 156,
      "src_ip": "192.168.1.100",
      "dst_ip": "8.8.8.8",
      "src_port": 54321,
      "dst_port": 443,
      "protocol": "TCP",
      "packet_size": 512,
      "prediction": "BENIGN",
      "confidence": 0.9532,
      "detection_type": "ml",
      "is_alert": false,
      "created_at": "2024-01-15T10:30:00"
    }
  ]
}
```

---

### GET /predict/prediction/{prediction_id}
Get specific prediction details.

**Response (200):**
```json
{
  "id": 156,
  "src_ip": "192.168.1.100",
  "dst_ip": "8.8.8.8",
  "src_port": 54321,
  "dst_port": 443,
  "protocol": "TCP",
  "packet_size": 512,
  "prediction": "BENIGN",
  "confidence": 0.9532,
  "detection_type": "ml",
  "is_alert": false,
  "created_at": "2024-01-15T10:30:00"
}
```

**Errors:**
- 404: Prediction not found

---

### GET /predict/stats
Get prediction statistics for authenticated user.

**Response (200):**
```json
{
  "total_predictions": 1000,
  "malicious": 45,
  "benign": 955,
  "malicious_percentage": 4.5,
  "open_alerts": 3
}
```

---

## 3. Alert Management Endpoints

### GET /alerts/
Get all alerts with optional filtering.

**Query Parameters:**
- `limit` (int, default=100): Maximum results
- `skip` (int, default=0): Number to skip
- `status` (string, optional): Filter by status - 'open', 'acknowledged', 'resolved'

**Response (200):**
```json
{
  "count": 5,
  "alerts": [
    {
      "id": 1,
      "alert_type": "port_scan",
      "severity": "high",
      "description": "Port scan detected: 12 unique ports attempted",
      "status": "open",
      "is_read": false,
      "created_at": "2024-01-15T10:30:00",
      "prediction": {
        "id": 156,
        "src_ip": "192.168.1.100",
        "dst_ip": "8.8.8.8",
        "src_port": 54321,
        "dst_port": 443,
        "protocol": "TCP",
        "packet_size": 512,
        "prediction": "MALICIOUS",
        "confidence": 0.85
      }
    }
  ]
}
```

---

### GET /alerts/{alert_id}
Get specific alert details.

**Response (200):**
```json
{
  "id": 1,
  "alert_type": "port_scan",
  "severity": "high",
  "description": "Port scan detected: 12 unique ports attempted",
  "status": "open",
  "is_read": false,
  "created_at": "2024-01-15T10:30:00",
  "prediction": {...}
}
```

---

### POST /alerts/{alert_id}/acknowledge
Mark alert as acknowledged.

**Response (200):**
```json
{
  "message": "Alert acknowledged"
}
```

---

### POST /alerts/{alert_id}/resolve
Mark alert as resolved.

**Response (200):**
```json
{
  "message": "Alert resolved"
}
```

---

### GET /alerts/summary
Get alert summary statistics.

**Response (200):**
```json
{
  "status": {
    "open": 3,
    "acknowledged": 2,
    "resolved": 15
  },
  "severity": {
    "critical": 1,
    "high": 4,
    "medium": 8,
    "low": 7
  }
}
```

---

## 4. Traffic Monitoring Endpoints

### GET /traffic/capture/status
Get packet capture status.

**Response (200):**
```json
{
  "is_capturing": true,
  "packet_count": 12354,
  "packet_rate": 245.67,
  "uptime_seconds": 3600,
  "unique_src_ips": 42,
  "queued_packets": 156
}
```

---

### POST /traffic/capture/start
Start packet capture.

**Response (200):**
```json
{
  "message": "Capture started"
}
```

---

### POST /traffic/capture/stop
Stop packet capture.

**Response (200):**
```json
{
  "message": "Capture stopped"
}
```

---

### GET /traffic/packets
Get buffered packets.

**Query Parameters:**
- `count` (int, optional): Number of packets to retrieve

**Response (200):**
```json
{
  "count": 50,
  "packets": [
    {
      "src_ip": "192.168.1.100",
      "dst_ip": "8.8.8.8",
      "src_port": 54321,
      "dst_port": 443,
      "protocol": "TCP",
      "packet_size": 512,
      "timestamp": "2024-01-15T10:30:00"
    }
  ]
}
```

---

### GET /traffic/stats
Get traffic statistics for time period.

**Query Parameters:**
- `days` (int, default=7): Number of days to analyze

**Response (200):**
```json
{
  "period_days": 7,
  "summary": {
    "total_packets": 50000,
    "malicious": 245,
    "benign": 49755,
    "malicious_percentage": 0.49,
    "alerts": 8,
    "avg_confidence": 0.8234
  },
  "protocols": {
    "TCP": 40000,
    "UDP": 9500,
    "ICMP": 500
  },
  "alerts_by_severity": {
    "critical": 1,
    "high": 3,
    "medium": 3,
    "low": 1
  }
}
```

---

### GET /traffic/top-ips
Get top source IPs by activity.

**Query Parameters:**
- `limit` (int, default=10): Number of IPs to return

**Response (200):**
```json
{
  "top_sources": [
    {
      "ip": "192.168.1.100",
      "packets": 5000,
      "total_bytes": 2500000,
      "malicious": 12
    },
    {
      "ip": "192.168.1.101",
      "packets": 4500,
      "total_bytes": 2250000,
      "malicious": 8
    }
  ]
}
```

---

### GET /traffic/top-ports
Get top destination ports by activity.

**Query Parameters:**
- `limit` (int, default=10): Number of ports to return

**Response (200):**
```json
{
  "top_ports": [
    {
      "port": 443,
      "connections": 15000,
      "malicious": 45
    },
    {
      "port": 80,
      "connections": 12000,
      "malicious": 30
    },
    {
      "port": 22,
      "connections": 5000,
      "malicious": 2
    }
  ]
}
```

---

## 5. Encrypted Log Endpoints (Admin Only)

### GET /logs/
Get encrypted audit logs. **Admin only**

**Query Parameters:**
- `limit` (int, default=100): Maximum results
- `skip` (int, default=0): Number to skip
- `decrypt` (bool, default=false): Decrypt logs

**Response (200):**
```json
{
  "count": 5,
  "logs": [
    {
      "id": 1,
      "log_level": "WARNING",
      "created_at": "2024-01-15T10:30:00",
      "data": {
        "ip_info": {
          "src_ip": "192.168.1.100",
          "dst_ip": "8.8.8.8"
        },
        "attack_type": "port_scan",
        "details": {
          "ports_attempted": 15,
          "duration": 60
        }
      }
    }
  ]
}
```

---

### GET /logs/{log_id}
Get specific encrypted log with decryption. **Admin only**

**Response (200):**
```json
{
  "id": 1,
  "log_level": "WARNING",
  "created_at": "2024-01-15T10:30:00",
  "data": {
    "ip_info": {...},
    "attack_type": "...",
    "details": {...}
  }
}
```

---

### GET /logs/prediction/{prediction_id}
Get all logs for a prediction. **Admin only**

**Response (200):**
```json
{
  "count": 3,
  "logs": [...]
}
```

---

### GET /logs/summary
Get log summary statistics. **Admin only**

**Query Parameters:**
- `days` (int, default=7): Number of days to analyze

**Response (200):**
```json
{
  "period_days": 7,
  "total_logs": 256,
  "attack_types": {
    "port_scan": 45,
    "dos": 12,
    "intrusion": 8
  },
  "log_levels": {
    "INFO": 100,
    "WARNING": 120,
    "ERROR": 36
  }
}
```

---

### POST /logs/cleanup
Delete logs older than retention period. **Admin only**

**Request:**
```json
{
  "retention_days": 90
}
```

**Response (200):**
```json
{
  "message": "Cleanup completed",
  "deleted_count": 145
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "error": "Error message describing what went wrong"
}
```

### HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request succeeded |
| 201 | Created - Resource created |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Missing or invalid token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error |

---

## Rate Limiting

No rate limiting is currently implemented. In production, consider adding:
- 100 requests/minute per user
- 1000 requests/minute per IP

---

## WebSocket Support (Future)

Real-time alert notifications via WebSocket are planned for future releases.

---

## Testing Endpoints

### Health Check
```http
GET /api/health
```

Returns system status without authentication.

---

End of API Documentation
