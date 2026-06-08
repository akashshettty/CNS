import React, { useState, useEffect } from 'react';
import { trafficService, alertService, predictionService } from '../services/apiService';
import TrafficChart from './TrafficChart';
import ModeToggle from './ModeToggle';
import './Dashboard.css';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [recentPredictions, setRecentPredictions] = useState([]);
  const [captureActive, setCaptureActive] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsData, alertsData, captureStatus, predictionsData] = await Promise.all([
        trafficService.getTrafficStats(),
        alertService.getAlerts(10),
        trafficService.getCaptureStatus(),
        predictionService.getPredictions(10)
      ]);
      
      setStats(statsData);
      setAlerts(alertsData.alerts || []);
      setCaptureActive(captureStatus.is_capturing);
      setRecentPredictions(predictionsData.predictions || []);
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
      <div className="dashboard-header-row">
        <h2>Dashboard Overview</h2>
        <div className="header-actions">
          <ModeToggle />
          <button 
            className={`capture-btn ${captureActive ? 'active' : ''}`}
            onClick={toggleCapture}
          >
            {captureActive ? '⏹️ Stop Capture' : '▶️ Start Capture'}
          </button>
        </div>
      </div>

      <div className="dashboard-stats">
        {stats && (
          <>
            <StatCard
              title="TOTAL PACKETS"
              value={stats.summary.total_packets.toLocaleString()}
              subtext="Analyzed in current session"
              icon="〰️"
              bars={[40, 60, 30, 80, 50, 70, 40]}
            />
            <StatCard
              title="MALICIOUS PACKETS"
              value={stats.summary.malicious.toLocaleString()}
              subtext={`${stats.summary.malicious_percentage.toFixed(1)}% of total traffic`}
              icon="⚠️"
              bars={[20, 30, 40, 20, 50, 30, 20]}
            />
            <StatCard
              title="OPEN ALERTS"
              value={stats.summary.alerts.toLocaleString()}
              subtext="Requires attention"
              icon="🚨"
              bars={[10, 10, 10, 20, 30, 20, 10]}
            />
            <StatCard
              title="AVG CONFIDENCE"
              value={`${(stats.summary.avg_confidence * 100).toFixed(1)}%`}
              subtext="Machine learning accuracy"
              icon="🎯"
              bars={[80, 85, 90, 88, 92, 85, 88]}
            />
          </>
        )}
      </div>

      <div className="dashboard-charts">
        {stats && <TrafficChart data={stats} />}
      </div>

      <div className="dashboard-insights-section">
        <h3>AI-Driven Insights & Alerts</h3>
        <div className="insights-grid">
          {alerts.slice(0, 3).map((alert, idx) => (
            <InsightCard key={alert.id || idx} alert={alert} />
          ))}
          {alerts.length === 0 && (
             <div className="no-insights">
               <p>No critical insights at this time. System performance is optimal.</p>
             </div>
          )}
        </div>
      </div>

      <div className="dashboard-table-section">
        <h3>High-Risk Connections Overview</h3>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>SOURCE IP <span>^</span></th>
                <th>DEST IP <span>^</span></th>
                <th>PROTOCOL <span>^</span></th>
                <th>PREDICTION <span>^</span></th>
                <th>CONFIDENCE <span>^</span></th>
                <th>DETECTION TYPE <span>^</span></th>
              </tr>
            </thead>
            <tbody>
              {recentPredictions.map((pred, idx) => (
                <tr key={pred.id || idx}>
                  <td>{pred.src_ip}:{pred.src_port}</td>
                  <td>{pred.dst_ip}:{pred.dst_port}</td>
                  <td>{pred.protocol}</td>
                  <td>
                    <span className={`status-badge ${pred.prediction.toLowerCase()}`}>
                      {pred.prediction}
                    </span>
                  </td>
                  <td>{(pred.confidence * 100).toFixed(1)}%</td>
                  <td>{pred.detection_type}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, subtext, icon, bars }) {
  return (
    <div className="stat-card">
      <div className="stat-card-header">
        <h4>{title}</h4>
        <div className="stat-icon">{icon}</div>
      </div>
      <div className="stat-card-body">
        <div className="stat-value">{value}</div>
        {subtext && <div className="stat-subtext">📈 {subtext}</div>}
      </div>
      <div className="stat-sparkline">
        {bars.map((height, i) => (
          <div key={i} className="sparkline-bar" style={{ height: `${height}%` }}></div>
        ))}
      </div>
    </div>
  );
}

function InsightCard({ alert }) {
  const isCritical = alert.severity === 'critical';
  const isHigh = alert.severity === 'high';
  
  const badgeClass = isCritical ? 'badge-critical' : isHigh ? 'badge-warning' : 'badge-info';
  const severityText = alert.severity.toUpperCase();

  return (
    <div className="insight-card">
      <div className="insight-header">
        <div className="insight-title">
          <span className="insight-icon">{isCritical ? '⚡' : isHigh ? '⚠️' : 'ℹ️'}</span>
          <h4>{alert.alert_type.replace('_', ' ').toUpperCase()} Detected</h4>
        </div>
        <span className={`severity-badge ${badgeClass}`}>{severityText}</span>
      </div>
      
      <p className="insight-desc">
        {alert.description}. Our predictive models indicate this matches a {alert.metadata?.detection_type || 'known'} threat signature.
      </p>

      <div className="insight-metrics">
        <div className="metric-box">
          <span className="metric-label">Confidence</span>
          <span className="metric-val">{(alert.metadata?.confidence * 100).toFixed(1)}%</span>
        </div>
        <div className="metric-box">
          <span className="metric-label">Target</span>
          <span className="metric-val">{alert.prediction_id ? `Packet #${alert.prediction_id}` : 'Multiple'}</span>
        </div>
      </div>

      <button className="insight-btn">View Details</button>
    </div>
  );
}
