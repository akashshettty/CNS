# Quick Start - Dual Mode Traffic System

## 5-Minute Setup

### Step 1: Verify Dependencies
All required packages are in `requirements.txt`. If not installed:
```bash
pip install -r requirements.txt
```

Key packages:
- `scapy==2.5.0` - For real-time packet capture
- `flask==2.3.2` - Web framework
- `scikit-learn==1.2.2` - ML models

### Step 2: Start Backend
```bash
# From project root
cd f:\CNS-main
python manage.py run
```

You should see:
```
✓ Traffic Mode Manager initialized
✓ Dataset simulator started
✓ Real-time packet capture initialized
 * Running on http://127.0.0.1:5000
```

### Step 3: Start Frontend
```bash
cd frontend
npm run dev
```

Frontend runs on `http://localhost:5173`

### Step 4: Login
- Username: `admin` (or create new user)
- Password: `password`

### Step 5: Use Mode Toggle
1. Go to Dashboard
2. Find **🔄 Traffic Mode** section at top
3. Select desired mode:
   - 📊 Dataset Simulation
   - 📡 Real-Time Capture
4. Click **▶ Start**
5. Monitor statistics in real-time

## Mode Comparison

### Dataset Simulation Mode
**Best For:**
- Testing & demonstrations
- Consistent traffic patterns
- Performance benchmarking
- Training & learning

**How to Use:**
```
1. Select "Dataset Simulation"
2. Adjust packet rate (default: 10 pkt/s)
3. Click Start
4. Watch alerts and predictions
```

**Packet Rate Options:**
- 1-10 pkt/s: Low volume, easy to monitor
- 10-50 pkt/s: Moderate testing
- 50-100 pkt/s: High-performance testing
- 100-1000 pkt/s: Stress testing

### Real-Time Packet Capture
**Best For:**
- Live network monitoring
- Real threat detection
- Production deployment
- Network analysis

**How to Use:**
```
1. Select "Real-Time Capture"
2. (Optional) Configure interface
3. Click Start
4. Capture live traffic
```

**Requirements:**
- Admin/root privileges
- Network interface available (eth0, wlan0, etc)
- Active network connection

## Dashboard Features

### Mode Toggle Panel
```
┌─────────────────────────────┐
│ 🔄 Traffic Mode      ● Active│
├─────────────────────────────┤
│ ◉ 📊 Dataset Simulation     │
│   Uses CSV datasets         │
│ ○ 📡 Real-Time Capture      │
│   Captures live packets     │
├─────────────────────────────┤
│ [▶ Start]  [⏹ Stop]        │
├─────────────────────────────┤
│ Rate: [10▼] [Update]        │
├─────────────────────────────┤
│ 📈 Statistics:              │
│ Packets: 1250               │
│ Rate: 10 pkt/s              │
│ Uptime: 125.3s              │
└─────────────────────────────┘
```

### Real-Time Updates
- Statistics refresh every 2 seconds
- Live packet counting
- Packet rate calculation
- Unique IP tracking

## API Endpoints

### Quick Command Examples

**Switch to Dataset Mode:**
```bash
curl -X POST http://localhost:5000/api/traffic/mode/switch \
  -H "Authorization: Bearer <YOUR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"mode": "dataset_simulation"}'
```

**Start Traffic:**
```bash
curl -X POST http://localhost:5000/api/traffic/start \
  -H "Authorization: Bearer <YOUR_TOKEN>"
```

**Get Status:**
```bash
curl -X GET http://localhost:5000/api/traffic/status \
  -H "Authorization: Bearer <YOUR_TOKEN>"
```

**Set Rate (Dataset Mode):**
```bash
curl -X POST http://localhost:5000/api/traffic/rate \
  -H "Authorization: Bearer <YOUR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"rate": 20}'
```

## Common Workflows

### Workflow 1: Quick Demo
```
1. Start application
2. Login to dashboard
3. Select "Dataset Simulation"
4. Click Start
5. Watch alerts in real-time
6. View statistics and charts
7. Check database logs
```

### Workflow 2: Production Monitoring
```
1. Start application
2. Select "Real-Time Capture"
3. Click Start
4. Monitor network threats
5. Review alerts and logs
6. Take action on suspicious traffic
```

### Workflow 3: Performance Testing
```
1. Select "Dataset Simulation"
2. Set rate to 500 pkt/s
3. Click Start
4. Monitor system performance
5. Adjust rate as needed
6. Review metrics and logs
```

### Workflow 4: Model Validation
```
1. Select "Dataset Simulation"
2. Run at different rates (10, 50, 100, 500 pkt/s)
3. Compare predictions with known labels
4. Validate model accuracy
5. Export results
```

## Monitoring & Debugging

### View Logs
**Backend logs:**
```bash
# Check Flask console output for traffic service logs
✓ Traffic Mode Manager initialized
✓ Dataset simulator started
✓ Real-time capture started
```

**Frontend logs:**
```
Open browser DevTools (F12)
Check Console tab for errors
```

### Check Database
```bash
# Query recent predictions
SELECT * FROM predictions ORDER BY created_at DESC LIMIT 10;

# Check alerts
SELECT * FROM alerts WHERE created_at > datetime('now', '-1 hour');

# View traffic mode config
SELECT * FROM traffic_mode;
```

### Performance Monitoring
- Dashboard shows real-time packet rates
- Monitor CPU usage in system
- Check memory usage in Task Manager
- Review database query times

## Troubleshooting

### Issue: Real-Time Capture Not Starting
**Solution:**
1. Run terminal as Administrator
2. Verify interface name
3. Close other packet capture tools
4. Check Scapy installation

### Issue: Dataset Simulation Slow
**Solution:**
1. Check CSV file size
2. Reduce generation rate
3. Restart backend service
4. Check available memory

### Issue: No Alerts Appearing
**Solution:**
1. Check packet count increasing
2. Verify model loaded correctly
3. Check confidence threshold
4. Review database logs

### Issue: High CPU Usage
**Solution:**
1. Reduce generation rate in dataset mode
2. Close unnecessary applications
3. Check system resources
4. Monitor packet buffer size

## Next Steps

1. **Explore Both Modes**
   - Try dataset simulation for quick testing
   - Test real-time capture on your network

2. **Customize Settings**
   - Adjust generation rates
   - Configure interfaces
   - Set alert thresholds

3. **Review Logs**
   - Check predictions accuracy
   - Review alert details
   - Analyze traffic patterns

4. **Integrate with Systems**
   - Forward alerts to email
   - Send to SIEM platform
   - Create custom rules

## Additional Resources

- **Full Documentation**: See `DUAL_MODE_IMPLEMENTATION.md`
- **API Documentation**: See `API_DOCUMENTATION.md`
- **System Summary**: See `SYSTEM_SUMMARY.md`
- **Flask Logs**: Check terminal output for errors

---

**Need Help?** Check the logs or review the documentation files in the project root.
