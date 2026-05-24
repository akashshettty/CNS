import requests

# Login
r = requests.post('http://localhost:5000/api/auth/login', json={'username': 'admin', 'password': 'admin@123'})
token = r.json()['access_token']
print('Logged in')

# Get alerts
r_alerts = requests.get('http://localhost:5000/api/alerts/?limit=20', headers={'Authorization': f'Bearer {token}'})
alerts = r_alerts.json()
print(f'Alerts response: {alerts}')

# Get predictions
r_preds = requests.get('http://localhost:5000/api/predict/predictions?limit=50', headers={'Authorization': f'Bearer {token}'})
preds = r_preds.json()
print(f'Total predictions: {preds.get("count", 0)}')

# Show malicious predictions
malicious = [p for p in preds.get('predictions', []) if p['prediction'] == 'MALICIOUS']
print(f'Malicious predictions: {len(malicious)}')
for p in malicious[:3]:
    print(f'  - ID {p["id"]}: {p["src_ip"]} -> {p["dst_ip"]} (confidence: {p["confidence"]})')
