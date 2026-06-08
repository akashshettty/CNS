# Dual Mode Network Intrusion Detection System - Master Guide

## 📋 Table of Contents

1. [Quick Overview](#quick-overview)
2. [File Guide](#file-guide)
3. [Getting Started](#getting-started)
4. [Feature Comparison](#feature-comparison)
5. [Architecture](#architecture)
6. [API Reference](#api-reference)
7. [Troubleshooting](#troubleshooting)

---

## Quick Overview

This AI-Based Network Intrusion Detection System now supports **TWO MODES**:

### 🎬 **Dataset Simulation Mode**
- Load traffic from CSV datasets
- Perfect for testing, demos, and learning
- Adjustable generation rates (1-1000 pkt/s)
- Consistent and reproducible scenarios

### 🔴 **Real-Time Packet Capture Mode**
- Capture REAL packets from your network
- Live threat detection
- Production-ready monitoring
- Per-IP statistics and analysis

**Toggle between modes in seconds** via the dashboard or API.

---

## File Guide

### 📚 Documentation Files
| File | Purpose |
|------|---------|
| **DUAL_MODE_IMPLEMENTATION.md** | Complete technical documentation |
| **DUAL_MODE_QUICKSTART.md** | 5-minute setup and usage guide |
| **DUAL_MODE_API_TESTING.md** | API endpoints and testing examples |
| **DUAL_MODE_CODE_CHANGES.md** | Code changes summary and migration |
| **DUAL_MODE_MASTER_GUIDE.md** | This file - overview and index |

### 💻 Backend Code Files

#### Services (Traffic Management)
- `backend/services/traffic_mode_manager.py` - Mode state management
- `backend/services/dataset_simulator.py` - CSV-based traffic generation
- `backend/services/realtime_capture.py` - Scapy-based packet capture
- `backend/services/unified_traffic_service.py` - Unified interface

#### Routes (API Endpoints)
- `backend/routes/traffic_mode_routes.py` - 7 new API endpoints

#### Models (Database)
- `backend/models/__init__.py` - TrafficMode model (new)

#### Application
- `backend/app.py` - Blueprint registration (updated)
- `backend/services/__init__.py` - Service exports (updated)
- `backend/routes/__init__.py` - Route exports (updated)

### 🎨 Frontend Code Files
- `frontend/src/components/ModeToggle.jsx` - Mode selector UI
- `frontend/src/components/ModeToggle.css` - Styling
- `frontend/src/components/Dashboard.jsx` - Integration (updated)

---

## Getting Started

### 1️⃣ **Installation** (5 minutes)

```bash
# All dependencies already included in requirements.txt
pip install -r requirements.txt

# No additional setup needed!
```

### 2️⃣ **Start Backend** (2 minutes)

```bash
cd f:\CNS-main
python manage.py run

# You should see:
# ✓ Traffic Mode Manager initialized
# ✓ Running on http://127.0.0.1:5000
```

### 3️⃣ **Start Frontend** (1 minute)

```bash
cd frontend
npm run dev

# You should see:
# ✓ Server running at http://localhost:5173
```

### 4️⃣ **Login to Dashboard**

- Go to http://localhost:5173
- Login with: `admin` / `password`
- See the Mode Toggle at top of dashboard ✨

### 5️⃣ **Test a Mode**

**Dataset Mode:**
1. Select 📊 Dataset Simulation
2. Adjust rate if needed
3. Click ▶ Start
4. Watch packets and alerts

**Real-Time Mode:**
1. Select 📡 Real-Time Capture
2. Click ▶ Start (requires admin)
3. Packets from your network appear
4. Real threats detected live

---

## Feature Comparison

```
┌────────────────────┬──────────────┬──────────────┐
│      Feature       │ Dataset Mode │ Real-Time    │
├────────────────────┼──────────────┼──────────────┤
│ Traffic Source     │ CSV Files    │ Live Network │
│ Setup Required     │ None         │ Admin/Root   │
│ Consistent Results │ Yes          │ No           │
│ Detection Types    │ ML + Rules   │ ML + Rules   │
│ Alerts             │ Yes          │ Yes          │
│ Logging            │ Yes          │ Yes          │
│ Encryption         │ Yes          │ Yes          │
│ Authentication     │ JWT          │ JWT          │
│ Configurable Rate  │ Yes (1-1000) │ N/A          │
│ Interface Config   │ N/A          │ Yes          │
│ Per-IP Stats       │ Yes          │ Yes          │
│ Dashboard Support  │ Yes          │ Yes          │
└────────────────────┴──────────────┴──────────────┘
```

---

## Architecture

### System Overview
```
┌─────────────────────────────────────────────────────────┐
│                    Web Dashboard                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │  ModeToggle Component                            │  │
│  │  [📊 Dataset] [📡 Real-Time] [Start] [Stop]   │  │
│  └──────────────────────────────────────────────────┘  │
└──────────────────┬──────────────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        │ REST API Calls      │
        │ /api/traffic/*      │
        └──────────┬──────────┘
                   │
        ┌──────────┴──────────────────┐
        │ traffic_mode_routes         │
        │ (Flask Blueprint)           │
        └──────────┬──────────────────┘
                   │
        ┌──────────┴──────────────────────────────────┐
        │  UnifiedTrafficService                      │
        │  (Unified interface for both modes)         │
        └──┬───────────────┬──────────────────────────┘
           │               │
    ┌──────┴─────┐  ┌──────┴──────────┐
    │ Dataset    │  │ Real-Time       │
    │ Simulator  │  │ Capture         │
    └──────┬─────┘  └──────┬──────────┘
           │               │
    ┌──────┴────────────────┴──────────┐
    │  PacketFeatureExtractor          │
    │  (Convert to ML features)        │
    └──────┬──────────────────────────┘
           │
    ┌──────┴──────────────────────┐
    │  Existing IDS System         │
    │  - ML Model (Random Forest)  │
    │  - Hybrid Detection          │
    │  - Alert Generation          │
    │  - Logging & Encryption      │
    └──────┬──────────────────────┘
           │
    ┌──────┴──────────────────────┐
    │  Results                     │
    │  - Predictions               │
    │  - Alerts                    │
    │  - Logs (encrypted)          │
    │  - Dashboard Updates         │
    └──────────────────────────────┘
```

### Service Architecture
```
TrafficModeManager (Singleton)
    │
    ├─ Manages: current mode, state
    │
UnifiedTrafficService (Singleton)
    │
    ├─ switch_mode()
    ├─ start_traffic()
    ├─ stop_traffic()
    ├─ get_next_packet()
    │
    ├─ DatasetSimulator
    │  ├─ load_dataset()
    │  ├─ get_next_packet()
    │  └─ set_generation_rate()
    │
    └─ RealTimePacketCapture
       ├─ sniff()
       ├─ get_next_packet()
       └─ get_packet_rate()
```

---

## API Reference

### Quick API Summary
```
GET  /api/traffic/mode              ← Get current mode
POST /api/traffic/mode/switch       ← Switch modes
POST /api/traffic/start             ← Start generation/capture
POST /api/traffic/stop              ← Stop generation/capture
POST /api/traffic/rate              ← Set rate (dataset mode)
POST /api/traffic/interface         ← Set interface (real-time mode)
GET  /api/traffic/status            ← Get detailed status
```

### Example: Switch to Dataset Mode
```bash
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "dataset_simulation"}'

# Response:
# {
#   "success": true,
#   "current_mode": "dataset_simulation",
#   "message": "Switched to dataset_simulation"
# }
```

### Example: Start Traffic
```bash
curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer YOUR_TOKEN"

# Response:
# {
#   "success": true,
#   "current_mode": "dataset_simulation",
#   "message": "Traffic generation started"
# }
```

### Example: Get Status
```bash
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer YOUR_TOKEN"

# Response shows comprehensive status
```

**See DUAL_MODE_API_TESTING.md for complete API documentation.**

---

## Common Workflows

### 📊 Demo Scenario
```
1. Start with dataset mode (default)
2. Set rate to 20 pkt/s
3. Start traffic
4. View live alerts and predictions
5. Verify database logging
6. Perfect for demos/training
```

### 🔴 Production Monitoring
```
1. Switch to real-time mode
2. Start packet capture (admin required)
3. Monitor network for real threats
4. Review alerts in dashboard
5. Export logs for compliance
```

### ⚡ Performance Testing
```
1. Use dataset mode
2. Set rate to 500+ pkt/s
3. Monitor CPU/memory usage
4. Verify alert generation
5. Check database performance
```

---

## Key Concepts

### 📊 Dataset Mode
**What:** Uses CSV files with pre-recorded network traffic
**When:** Testing, demos, training, reproducible scenarios
**How:** 
1. CSV loads at startup (auto-discovery)
2. Packets cycle through dataset
3. Random variations applied (ports, payload)
4. Adjustable generation rate

**Example Dataset Structure:**
```csv
Source IP,Destination IP,Source Port,Destination Port,Protocol,Total Length,Label
192.168.1.100,8.8.8.8,54321,443,TCP,512,BENIGN
10.0.0.50,192.168.1.1,65432,22,TCP,1024,MALICIOUS
```

### 📡 Real-Time Mode
**What:** Captures actual packets from network interface
**When:** Live monitoring, threat detection, production
**How:**
1. Scapy captures packets from interface
2. Features extracted per packet
3. ML model predicts (BENIGN/MALICIOUS)
4. Hybrid detection (ML + rules)
5. Alerts generated immediately

**Captured Data:**
- Source IP, Destination IP
- Source Port, Destination Port
- Protocol (TCP, UDP, ICMP)
- Packet Size
- Timestamp

### 🔄 Mode Switching
**How It Works:**
1. Stop current mode (if running)
2. Save current statistics
3. Switch mode in TrafficModeManager
4. Reset packet counters
5. Ready to start new mode

**Time to Switch:** <100ms

---

## Troubleshooting

### ❌ Real-Time Mode Not Starting

**Problem:** "Permission denied"
- **Solution:** Run terminal as Administrator (Windows) or use `sudo` (Linux)

**Problem:** "Interface not found"
- **Solution:** Check interface name (`ipconfig` on Windows, `ifconfig` on Linux)
- Try common names: `wlan0`, `eth0`, `Ethernet`, `WiFi`

**Problem:** No packets captured
- **Solution:** 
  - Verify network is active
  - Check if other packet capture tools are running
  - Try on different network

### ❌ Dataset Mode Issues

**Problem:** "Dataset not found"
- **Solution:** 
  - Check CSV file exists in `dataset/` folder
  - Fallback minimal dataset will be used
  - Check logs for warnings

**Problem:** "Slow packet generation"
- **Solution:**
  - Increase generation rate
  - Check CSV file size
  - Verify system has enough memory

### ❌ No Alerts Appearing

**Problem:** Traffic running but no alerts
- **Solution:**
  - Check packet count increasing (use Status endpoint)
  - Verify ML model loaded correctly
  - Check database connectivity
  - Review prediction confidence scores
  - Verify alert threshold settings

**Problem:** False positives/negatives
- **Solution:**
  - Review model accuracy on test data
  - Adjust confidence threshold
  - Check dataset quality
  - Consider model retraining

### ❌ API Errors

**Problem:** "401 Unauthorized"
- **Solution:** 
  - Verify JWT token is valid
  - Relogin to get new token
  - Check token expiration

**Problem:** "400 Bad Request"
- **Solution:**
  - Check request body format
  - Verify all required fields present
  - Check parameter validation

**Problem:** "500 Internal Error"
- **Solution:**
  - Check Flask console for error message
  - Verify database connectivity
  - Restart backend service
  - Check logs

### ⚠️ Performance Issues

**Problem:** High CPU usage
- **Solution:**
  - Reduce generation rate (dataset mode)
  - Close other applications
  - Check system resources

**Problem:** High memory usage
- **Solution:**
  - Reduce packet buffer size
  - Stop traffic periodically
  - Check for memory leaks

**Problem:** Slow API responses
- **Solution:**
  - Check database query performance
  - Verify network connectivity
  - Review system resources

---

## Next Steps

1. **📖 Read Documentation**
   - Start: DUAL_MODE_QUICKSTART.md (5 min read)
   - Deep dive: DUAL_MODE_IMPLEMENTATION.md (30 min read)

2. **🧪 Test APIs**
   - Use examples in DUAL_MODE_API_TESTING.md
   - Try with Postman or curl
   - Test both modes

3. **🎨 Customize**
   - Adjust generation rates
   - Configure network interfaces
   - Modify alert thresholds
   - Update CSS styling

4. **📊 Monitor**
   - Watch live alerts
   - Review logs
   - Check statistics
   - Validate predictions

5. **🚀 Deploy**
   - Test in production network
   - Configure backup/logging
   - Set up monitoring
   - Create runbooks

---

## Support Resources

| Resource | Location |
|----------|----------|
| Quick Start | DUAL_MODE_QUICKSTART.md |
| Full Docs | DUAL_MODE_IMPLEMENTATION.md |
| API Testing | DUAL_MODE_API_TESTING.md |
| Code Changes | DUAL_MODE_CODE_CHANGES.md |
| Backend Logs | Flask console output |
| Frontend Logs | Browser console (F12) |
| Database | SQLite at `instance/ids_system.db` |

---

## Version Information

- **Implementation Date:** January 2024
- **Backend:** Python 3.7+, Flask 2.3.2
- **Frontend:** React, JavaScript ES6+
- **Database:** SQLite (with SQL migration support)
- **Security:** JWT + AES Encryption

---

## Summary

✅ **Dual mode implementation complete**
- Dataset simulation for testing
- Real-time capture for production
- Seamless mode switching
- Unified API and UI
- Full backward compatibility
- Zero breaking changes

🎯 **You can now:**
- Use same system for testing AND production
- Switch between modes in seconds
- Enjoy live traffic analysis
- Monitor real network threats
- Maintain audit trails
- Integrate with other tools

🚀 **Ready to go!** Start using it now:
1. Run backend: `python manage.py run`
2. Run frontend: `npm run dev`
3. Login to dashboard
4. Toggle mode and start monitoring!

---

**Questions?** Check the documentation files or review the logs.

**Found a bug?** Check error messages in console or logs.

**Want to extend?** See DUAL_MODE_CODE_CHANGES.md for architecture overview.

---

**Happy Network Intrusion Detection! 🛡️**
