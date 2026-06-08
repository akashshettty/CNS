# Dual Mode API Testing Guide

## Setup for Testing

### 1. Get Authentication Token
```bash
# First, login to get access token
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "password"
  }'

# Response will include:
# {
#   "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
#   "user": {...}
# }

# Save token for use in other requests
TOKEN="your_token_here"
```

### 2. Set Environment Variable (Optional)
```bash
# PowerShell
$TOKEN = "your_token_here"

# Bash
export TOKEN="your_token_here"
```

## Traffic Mode Routes Testing

### Test 1: Get Current Mode
**Purpose:** Check current mode and status

```bash
curl -X GET http://localhost:5000/api/traffic/mode \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response (200):**
```json
{
  "current_mode": "dataset_simulation",
  "is_active": false,
  "mode_stats": {
    "current_mode": "dataset_simulation",
    "is_active": false,
    "packet_count": 0,
    "packet_rate": 0.0,
    "uptime_seconds": 0.0,
    "mode_started_at": "2024-01-15T10:30:00"
  }
}
```

---

### Test 2: Switch to Dataset Simulation Mode
**Purpose:** Switch to dataset simulation

```bash
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "dataset_simulation"
  }'
```

**Expected Response (200):**
```json
{
  "success": true,
  "current_mode": "dataset_simulation",
  "message": "Switched to dataset_simulation"
}
```

**Error Response (400) - Invalid Mode:**
```json
{
  "success": false,
  "error": "Invalid mode: invalid_mode",
  "current_mode": "dataset_simulation"
}
```

---

### Test 3: Switch to Real-Time Capture Mode
**Purpose:** Switch to real-time packet capture

```bash
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "real_time_capture"
  }'
```

**Expected Response (200):**
```json
{
  "success": true,
  "current_mode": "real_time_capture",
  "message": "Switched to real_time_capture"
}
```

---

### Test 4: Start Traffic Generation
**Purpose:** Start traffic in current mode

```bash
curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response (200) - Dataset Mode:**
```json
{
  "success": true,
  "current_mode": "dataset_simulation",
  "message": "Traffic generation started"
}
```

**Expected Response (200) - Real-Time Mode:**
```json
{
  "success": true,
  "current_mode": "real_time_capture",
  "message": "Traffic generation started"
}
```

**Error Response (400) - Already Running:**
```json
{
  "success": false,
  "error": "Traffic already running",
  "current_mode": "dataset_simulation"
}
```

---

### Test 5: Stop Traffic Generation
**Purpose:** Stop traffic in current mode

```bash
curl -X POST http://localhost:5000/api/traffic/stop \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response (200):**
```json
{
  "success": true,
  "current_mode": "dataset_simulation",
  "message": "Traffic generation stopped"
}
```

---

### Test 6: Set Generation Rate (Dataset Mode Only)
**Purpose:** Set packet generation rate for dataset simulation

```bash
# Valid rate: 1-1000 packets per second
curl -X POST http://localhost:5000/api/traffic/rate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rate": 50
  }'
```

**Expected Response (200):**
```json
{
  "success": true,
  "generation_rate": 50
}
```

**Error Response (400) - Invalid Rate:**
```json
{
  "success": false,
  "error": "Rate must be between 1 and 1000"
}
```

**Error Response (400) - Wrong Mode:**
```json
{
  "success": false,
  "error": "Only available in dataset simulation mode"
}
```

---

### Test 7: Configure Network Interface
**Purpose:** Set network interface for real-time capture

```bash
curl -X POST http://localhost:5000/api/traffic/interface \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "interface": "wlan0"
  }'
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Interface configured: wlan0"
}
```

**Error Response (400) - Traffic Running:**
```json
{
  "success": false,
  "error": "Cannot change interface while traffic is running"
}
```

---

### Test 8: Get Detailed Status
**Purpose:** Get comprehensive traffic status

```bash
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response (200) - Dataset Mode Running:**
```json
{
  "current_mode": "dataset_simulation",
  "is_active": true,
  "mode_stats": {
    "current_mode": "dataset_simulation",
    "is_active": true,
    "packet_count": 1250,
    "packet_rate": 10.5,
    "uptime_seconds": 125.3,
    "mode_started_at": "2024-01-15T10:30:00"
  },
  "mode_details": {
    "total_packets_in_dataset": 5000,
    "packets_generated": 1250,
    "current_generation_rate": 10,
    "is_running": true
  }
}
```

**Expected Response (200) - Real-Time Mode Running:**
```json
{
  "current_mode": "real_time_capture",
  "is_active": true,
  "mode_stats": {
    "current_mode": "real_time_capture",
    "is_active": true,
    "packet_count": 5000,
    "packet_rate": 45.2,
    "uptime_seconds": 110.5,
    "mode_started_at": "2024-01-15T10:32:00"
  },
  "mode_details": {
    "is_capturing": true,
    "total_packets": 5000,
    "packet_rate": 45.2,
    "uptime_seconds": 110.5,
    "unique_ips": 24,
    "queue_size": 50
  }
}
```

---

## Complete Test Sequence

### Scenario 1: Dataset Mode Testing
```bash
# 1. Get initial status
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer $TOKEN"

# 2. Switch to dataset mode
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "dataset_simulation"}'

# 3. Set generation rate to 20 pkt/s
curl -X POST http://localhost:5000/api/traffic/rate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"rate": 20}'

# 4. Start traffic
curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer $TOKEN"

# 5. (Wait 10 seconds)
# 6. Get status
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer $TOKEN"

# 7. Stop traffic
curl -X POST http://localhost:5000/api/traffic/stop \
  -H "Authorization: Bearer $TOKEN"
```

### Scenario 2: Real-Time Mode Testing
```bash
# 1. Switch to real-time mode
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "real_time_capture"}'

# 2. (Optional) Configure interface
curl -X POST http://localhost:5000/api/traffic/interface \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"interface": "wlan0"}'

# 3. Start traffic (requires admin)
curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer $TOKEN"

# 4. (Wait 10 seconds for packets)
# 5. Get status
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer $TOKEN"

# 6. Stop traffic
curl -X POST http://localhost:5000/api/traffic/stop \
  -H "Authorization: Bearer $TOKEN"
```

### Scenario 3: Mode Switching
```bash
# 1. Start in dataset mode
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "dataset_simulation"}'

curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer $TOKEN"

# 2. (Wait 5 seconds)
# 3. Stop traffic
curl -X POST http://localhost:5000/api/traffic/stop \
  -H "Authorization: Bearer $TOKEN"

# 4. Switch to real-time mode
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "real_time_capture"}'

# 5. Start traffic
curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer $TOKEN"

# 6. (Wait 5 seconds)
# 7. Get status
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer $TOKEN"
```

---

## Using Postman for Testing

### 1. Create New Collection
- Name: "Dual Mode IDS"

### 2. Add Requests

**Get Token:**
- Method: POST
- URL: `http://localhost:5000/api/auth/login`
- Body (JSON):
```json
{
  "username": "admin",
  "password": "password"
}
```

**Get Current Mode:**
- Method: GET
- URL: `http://localhost:5000/api/traffic/mode`
- Headers: `Authorization: Bearer {{token}}`

**Start Traffic:**
- Method: POST
- URL: `http://localhost:5000/api/traffic/start`
- Headers: `Authorization: Bearer {{token}}`

**Set Rate:**
- Method: POST
- URL: `http://localhost:5000/api/traffic/rate`
- Headers: `Authorization: Bearer {{token}}`
- Body (JSON):
```json
{
  "rate": 50
}
```

### 3. Use Variables
- Set `token` variable in Environment
- Set `base_url` = `http://localhost:5000`

---

## Testing with Python

```python
import requests
import json

BASE_URL = "http://localhost:5000"

# Get token
auth_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "admin", "password": "password"}
)
token = auth_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Test 1: Get current mode
response = requests.get(
    f"{BASE_URL}/api/traffic/mode",
    headers=headers
)
print(f"Current Mode: {response.json()}")

# Test 2: Switch to dataset mode
response = requests.post(
    f"{BASE_URL}/api/traffic/mode/switch",
    headers=headers,
    json={"mode": "dataset_simulation"}
)
print(f"Switch Response: {response.json()}")

# Test 3: Start traffic
response = requests.post(
    f"{BASE_URL}/api/traffic/start",
    headers=headers
)
print(f"Start Response: {response.json()}")

# Test 4: Set rate
response = requests.post(
    f"{BASE_URL}/api/traffic/rate",
    headers=headers,
    json={"rate": 50}
)
print(f"Rate Response: {response.json()}")

# Test 5: Get status
response = requests.get(
    f"{BASE_URL}/api/traffic/status",
    headers=headers
)
print(f"Status: {json.dumps(response.json(), indent=2)}")

# Test 6: Stop traffic
response = requests.post(
    f"{BASE_URL}/api/traffic/stop",
    headers=headers
)
print(f"Stop Response: {response.json()}")
```

---

## Validation Checklist

- [ ] Can switch between modes
- [ ] Traffic starts and stops correctly
- [ ] Generation rate updates in dataset mode
- [ ] Status updates show correct packet counts
- [ ] Real-time mode captures packets (with admin)
- [ ] Alerts are generated for malicious traffic
- [ ] Database logs show activity
- [ ] Frontend reflects changes immediately
- [ ] Statistics update every 2 seconds
- [ ] No errors in console logs

---

## Performance Test Results

After running tests, verify:
- Packet count increases over time
- Packet rate stabilizes at set value (dataset mode)
- CPU usage acceptable (<30%)
- Memory usage stable (<500MB)
- Database responsive (<1s query time)
- Frontend updates smooth
- No memory leaks after extended run

---

For issues, check logs and ensure:
1. Backend is running (`python manage.py run`)
2. Frontend is running (`npm run dev`)
3. Database is initialized
4. Authentication token is valid
5. Network permissions granted (for real-time mode)
