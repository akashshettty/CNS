import React, { useState, useEffect } from 'react';
import { trafficService, alertService } from '../services/apiService';
import TrafficChart from './TrafficChart';
import AlertCard from './AlertCard';
import './Dashboard.css';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [topIPs, setTopIPs] = useState([]);
  const [captureActive, setCaptureActive] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsData, alertsData, captureStatus] = await Promise.all([
        trafficService.getTrafficStats(),
        alertService.getAlerts(10),
        trafficService.getCaptureStatus()
      ]);
      
      setStats(statsData);
      setAlerts(alertsData.alerts || []);
      setCaptureActive(captureStatus.is_capturing);
    } catch (error) {
      console.error('Error loading dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const toggleCapture = async () => {
    try {
      if (captureActive) {
        await trafficService.stopCapture();
      } else {
        await trafficService.startCapture();
      }
      loadDashboardData();
    } catch (error) {
      console.error('Error toggling capture:', error);
    }
  };

  if (loading) {
    return <div className="dashboard loading">Loading...</div>;
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h2>Network Traffic Dashboard</h2>
        <button 
          className={`capture-btn ${captureActive ? 'active' : ''}`}
          onClick={toggleCapture}
        >
          {captureActive ? '⏹️ Stop Capture' : '▶️ Start Capture'}
        </button>
      </header>

      <div className="dashboard-stats">
        {stats && (
          <>
            <StatCard
              title="Total Packets"
              value={stats.summary.total_packets}
              icon="📦"
            />
            <StatCard
              title="Malicious"
              value={stats.summary.malicious}
              subtext={`${stats.summary.malicious_percentage.toFixed(2)}%`}
              icon="🚨"
            />
            <StatCard
              title="Alerts"
              value={stats.summary.alerts}
              icon="⚠️"
            />
            <StatCard
              title="Avg Confidence"
              value={`${(stats.summary.avg_confidence * 100).toFixed(1)}%`}
              icon="📊"
            />
          </>
        )}
      </div>

      <div className="dashboard-charts">
        {stats && <TrafficChart data={stats} />}
      </div>

      <div className="dashboard-alerts">
        <h3>Recent Alerts</h3>
        <div className="alerts-list">
          {alerts.length > 0 ? (
            alerts.map(alert => (
              <AlertCard key={alert.id} alert={alert} />
            ))
          ) : (
            <p className="no-alerts">No alerts at this time</p>
          )}
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, subtext, icon }) {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <div className="stat-content">
        <h4>{title}</h4>
        <p className="stat-value">{value}</p>
        {subtext && <p className="stat-subtext">{subtext}</p>}
      </div>
    </div>
  );
}
