# Testing & Verification Guide

Complete guide to test and verify all features of the IDS system.

## Prerequisites

- Backend running on http://localhost:5000
- Frontend running on http://localhost:5173
- You're logged in as admin user

---

## 1. Authentication Testing

### 1.1 Login Flow

**Test**: User can login with correct credentials

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin@123"}'
```

**Expected Response** (200):
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAi...",
  "refresh_token": "eyJ0eXAi...",
  "user": {"id": 1, "username": "admin", "role": "admin", ...}
}
```

### 1.2 Get Current User

**Test**: Can retrieve authenticated user info

```bash
curl -X GET http://localhost:5000/api/auth/me \
  -H "Authorization: Bearer {ACCESS_TOKEN}"
```

**Expected Response** (200):
```json
{
  "id": 1,
  "username": "admin",
  "role": "admin",
  "is_active": true
}
```

### 1.3 Refresh Token

**Test**: Can refresh access token

```bash
curl -X POST http://localhost:5000/api/auth/refresh \
  -H "Authorization: Bearer {REFRESH_TOKEN}"
```

**Expected Response** (200):
```json
{
  "access_token": "eyJ0eXAi..."
}
```

### 1.4 Invalid Credentials

**Test**: Login fails with wrong password

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"wrong"}'
```

**Expected Response** (401):
```json
{"error": "Invalid credentials"}
```

---

## 2. Prediction & Detection Testing

### 2.1 Analyze Single Packet

**Test**: Can analyze a packet

```bash
curl -X POST http://localhost:5000/api/predict/analyze \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "src_ip": "192.168.1.100",
    "dst_ip": "8.8.8.8",
    "src_port": 54321,
    "dst_port": 443,
    "protocol": "TCP",
    "packet_size": 512
  }'
```

**Expected Response** (200):
```json
{
  "prediction_id": 1,
  "result": {
    "is_malicious": false,
    "confidence": 0.85,
    "detection_type": "ml",
    "reasons": [],
    "severity": "low"
  }
}
```

### 2.2 Batch Analysis

**Test**: Can analyze multiple packets

```bash
curl -X POST http://localhost:5000/api/predict/batch \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "packets": [
      {"src_ip": "192.168.1.100", "dst_ip": "8.8.8.8", "src_port": 12345, "dst_port": 443, "protocol": "TCP", "packet_size": 512},
      {"src_ip": "192.168.1.101", "dst_ip": "1.1.1.1", "src_port": 22222, "dst_port": 22, "protocol": "TCP", "packet_size": 256}
    ]
  }'
```

**Expected Response** (200):
```json
{
  "total": 2,
  "processed": 2,
  "results": [...]
}
```

### 2.3 Trigger Malicious Alert

**Test**: Port scan detection (multiple ports)

```bash
# Run this multiple times with different ports
for port in 21 22 23 25 53 80 443 8080 8443 3306 5432 27017; do
  curl -X POST http://localhost:5000/api/predict/analyze \
    -H "Authorization: Bearer {TOKEN}" \
    -H "Content-Type: application/json" \
    -d "{
      \"src_ip\": \"192.168.1.50\",
      \"dst_ip\": \"10.0.0.1\",
      \"src_port\": 12345,
      \"dst_port\": $port,
      \"protocol\": \"TCP\",
      \"packet_size\": 256
    }"
done
```

**Expected**: Should generate port_scan alert with high severity

### 2.4 Get Predictions

**Test**: Can retrieve prediction history

```bash
curl -X GET "http://localhost:5000/api/predict/predictions?limit=10" \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "count": 10,
  "predictions": [
    {
      "id": 1,
      "src_ip": "...",
      "dst_ip": "...",
      "prediction": "BENIGN",
      "confidence": 0.95,
      "created_at": "2024-01-15T10:30:00"
    }
  ]
}
```

### 2.5 Get Prediction Stats

**Test**: Can retrieve prediction statistics

```bash
curl -X GET http://localhost:5000/api/predict/stats \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "total_predictions": 10,
  "malicious": 1,
  "benign": 9,
  "malicious_percentage": 10.0,
  "open_alerts": 1
}
```

---

## 3. Alert Management Testing

### 3.1 Get All Alerts

**Test**: Can retrieve alerts

```bash
curl -X GET http://localhost:5000/api/alerts/ \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "count": 1,
  "alerts": [
    {
      "id": 1,
      "alert_type": "port_scan",
      "severity": "high",
      "status": "open",
      "created_at": "2024-01-15T10:30:00"
    }
  ]
}
```

### 3.2 Filter Alerts by Status

**Test**: Can filter alerts

```bash
curl -X GET "http://localhost:5000/api/alerts/?status=open" \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected**: Only open alerts returned

### 3.3 Acknowledge Alert

**Test**: Can acknowledge an alert (requires ALERT_ID)

```bash
curl -X POST http://localhost:5000/api/alerts/1/acknowledge \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{"message": "Alert acknowledged"}
```

### 3.4 Resolve Alert

**Test**: Can resolve an alert

```bash
curl -X POST http://localhost:5000/api/alerts/1/resolve \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{"message": "Alert resolved"}
```

### 3.5 Alert Summary

**Test**: Can get alert statistics

```bash
curl -X GET http://localhost:5000/api/alerts/summary \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "status": {"open": 0, "acknowledged": 1, "resolved": 0},
  "severity": {"critical": 0, "high": 0, "medium": 1, "low": 0}
}
```

---

## 4. Traffic Monitoring Testing

### 4.1 Capture Status

**Test**: Can check capture status

```bash
curl -X GET http://localhost:5000/api/traffic/capture/status \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "is_capturing": false,
  "packet_count": 0,
  "packet_rate": 0.0,
  "uptime_seconds": 0
}
```

### 4.2 Start Capture

**Test**: Can start packet capture

```bash
curl -X POST http://localhost:5000/api/traffic/capture/start \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{"message": "Capture started"}
```

### 4.3 Check Status Again

**Test**: Status should show capture is active

```bash
curl -X GET http://localhost:5000/api/traffic/capture/status \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected**: `is_capturing` should be `true`

### 4.4 Get Packets

**Test**: Can retrieve captured packets

```bash
curl -X GET http://localhost:5000/api/traffic/packets?count=5 \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "count": 5,
  "packets": [...]
}
```

### 4.5 Traffic Statistics

**Test**: Can get traffic stats

```bash
curl -X GET "http://localhost:5000/api/traffic/stats?days=7" \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "period_days": 7,
  "summary": {
    "total_packets": 0,
    "malicious": 0,
    "benign": 0
  }
}
```

### 4.6 Top IPs

**Test**: Can get top source IPs

```bash
curl -X GET "http://localhost:5000/api/traffic/top-ips?limit=5" \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "top_sources": [...]
}
```

### 4.7 Top Ports

**Test**: Can get top destination ports

```bash
curl -X GET "http://localhost:5000/api/traffic/top-ports?limit=5" \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{
  "top_ports": [...]
}
```

### 4.8 Stop Capture

**Test**: Can stop capture

```bash
curl -X POST http://localhost:5000/api/traffic/capture/stop \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected Response** (200):
```json
{"message": "Capture stopped"}
```

---

## 5. Encrypted Logs Testing (Admin Only)

### 5.1 Get All Logs

**Test**: Admin can view encrypted logs

```bash
curl -X GET "http://localhost:5000/api/logs/?decrypt=true" \
  -H "Authorization: Bearer {ADMIN_TOKEN}"
```

**Expected Response** (200):
```json
{
  "count": 0,
  "logs": []
}
```

### 5.2 Non-Admin Access Denied

**Test**: Non-admin users cannot access logs

```bash
curl -X GET http://localhost:5000/api/logs/ \
  -H "Authorization: Bearer {ANALYST_TOKEN}"
```

**Expected Response** (403):
```json
{"error": "Admin access required"}
```

### 5.3 Log Summary

**Test**: Admin can view log statistics

```bash
curl -X GET "http://localhost:5000/api/logs/summary?days=7" \
  -H "Authorization: Bearer {ADMIN_TOKEN}"
```

**Expected Response** (200):
```json
{
  "period_days": 7,
  "total_logs": 0,
  "attack_types": {},
  "log_levels": {}
}
```

---

## 6. Frontend Testing

### 6.1 Login Page

**Test**: Can access login page
1. Navigate to http://localhost:5173
2. Should see login form
3. Try logging in with admin/admin@123
4. Should redirect to dashboard

### 6.2 Dashboard

**Test**: Dashboard displays correctly
1. After login, should see statistics cards
2. Charts should be visible
3. "Start Capture" button should be available

### 6.3 Alerts Page

**Test**: Can navigate to alerts
1. Click "Alerts" in navbar
2. Should display alerts table
3. Should have filter by status
4. Can acknowledge/resolve alerts

### 6.4 Logs Page (Admin)

**Test**: Only admin can view logs
1. Login as admin
2. Click "Logs" in navbar
3. Should display encrypted logs
4. Can view and decrypt log details

### 6.5 Logout

**Test**: Can logout
1. Click username in navbar
2. Select "Logout"
3. Should be redirected to login page

---

## 7. Security Testing

### 7.1 Invalid Token

**Test**: API rejects invalid tokens

```bash
curl -X GET http://localhost:5000/api/predict/predictions \
  -H "Authorization: Bearer invalid.token.here"
```

**Expected Response** (401):
```json
{"error": "Invalid or expired token"}
```

### 7.2 Expired Token

**Test**: Can refresh expired token

```bash
# Use refresh token
curl -X POST http://localhost:5000/api/auth/refresh \
  -H "Authorization: Bearer {REFRESH_TOKEN}"
```

**Expected**: New access token returned

### 7.3 Unauthorized Resource

**Test**: Cannot access resources without token

```bash
curl -X GET http://localhost:5000/api/predict/predictions
```

**Expected Response** (401):
```json
{"error": "Unauthorized"}
```

### 7.4 Role-Based Access

**Test**: Analyst cannot access admin logs

```bash
curl -X GET http://localhost:5000/api/logs/ \
  -H "Authorization: Bearer {ANALYST_TOKEN}"
```

**Expected Response** (403):
```json
{"error": "Admin access required"}
```

---

## 8. CLI Testing

### 8.1 List Users

**Test**: CLI lists all users

```bash
python manage.py list-users
```

**Expected Output**:
```
Users:
  ✓ admin (admin) - admin@cns-ids.local
  ✓ analyst (analyst) - analyst@cns-ids.local
```

### 8.2 System Statistics

**Test**: CLI shows system stats

```bash
python manage.py stats
```

**Expected Output**:
```
System Statistics:
  Users:             2
  Total Predictions: 0
    - Benign:        0
    - Malicious:     0
  Total Alerts:      0
    - Open:          0
```

### 8.3 Health Check

**Test**: CLI checks system health

```bash
python manage.py check-health
```

**Expected Output**:
```
Checking system health...
  ✓ Database: OK
  ✓ Models: OK
  ✓ ML Model: Loaded
✓ Health check complete
```

---

## 9. Integration Testing

### 9.1 Complete Packet Analysis Flow

```bash
# 1. Analyze packet (benign)
RESPONSE=$(curl -s -X POST http://localhost:5000/api/predict/analyze \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "src_ip": "192.168.1.100",
    "dst_ip": "8.8.8.8",
    "src_port": 54321,
    "dst_port": 443,
    "protocol": "TCP",
    "packet_size": 512
  }')

PREDICTION_ID=$(echo $RESPONSE | jq -r '.prediction_id')
echo "Prediction created: $PREDICTION_ID"

# 2. Retrieve prediction
curl -s -X GET http://localhost:5000/api/predict/prediction/$PREDICTION_ID \
  -H "Authorization: Bearer {TOKEN}" | jq .

# 3. Check for alerts
curl -s -X GET http://localhost:5000/api/alerts/ \
  -H "Authorization: Bearer {TOKEN}" | jq '.alerts | length'
```

---

## 10. Performance Testing

### 10.1 Batch Processing

**Test**: Process 100 packets efficiently

```bash
# Create array of 100 packets
PACKETS=$(jq -n '[range(100) | {src_ip: "192.168.1.\(.+1)", dst_ip: "8.8.8.8", src_port: (10000 + .), dst_port: 443, protocol: "TCP", packet_size: 512}]')

time curl -X POST http://localhost:5000/api/predict/batch \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"packets\": $PACKETS}"
```

**Expected**: Should complete in under 5 seconds

### 10.2 API Response Time

**Test**: Measure response times

```bash
# Measure get alerts response time
time curl -X GET http://localhost:5000/api/alerts/ \
  -H "Authorization: Bearer {TOKEN}"
```

**Expected**: <500ms response time

---

## Test Results Template

Use this to document your test results:

```
Test Suite: IDS System
Date: ____________________
Tester: ____________________

Authentication:    [ ] PASS [ ] FAIL
Predictions:       [ ] PASS [ ] FAIL
Alerts:            [ ] PASS [ ] FAIL
Traffic:           [ ] PASS [ ] FAIL
Logs (Admin):      [ ] PASS [ ] FAIL
Frontend:          [ ] PASS [ ] FAIL
Security:          [ ] PASS [ ] FAIL
CLI:               [ ] PASS [ ] FAIL
Integration:       [ ] PASS [ ] FAIL
Performance:       [ ] PASS [ ] FAIL

Overall: [ ] PASS [ ] FAIL

Notes:
_________________________________________________
_________________________________________________
_________________________________________________
```

---

## Debugging Commands

```bash
# View Flask logs in real-time
tail -f flask.log

# Clear database for fresh testing
rm ids_system.db

# Reset database
python manage.py reset-db --yes

# View SQLite database
sqlite3 ids_system.db

# Check open ports
netstat -tuln | grep 5000
netstat -tuln | grep 5173

# View network interfaces (for packet capture)
ip addr show  # Linux
ifconfig      # macOS
ipconfig      # Windows
```

---

**Congratulations!** If all tests pass, your IDS system is fully functional and ready for production use.
