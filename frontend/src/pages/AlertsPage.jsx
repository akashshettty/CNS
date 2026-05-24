import React, { useState, useEffect } from 'react';
import { alertService } from '../services/apiService';
import './AlertsPage.css';

export default function AlertsPage() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('open');

  useEffect(() => {
    loadAlerts();
  }, [filter]);

  const loadAlerts = async () => {
    try {
      setLoading(true);
      const data = await alertService.getAlerts(100, 0, filter);
      setAlerts(data.alerts || []);
    } catch (error) {
      console.error('Error loading alerts:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async (alertId) => {
    try {
      await alertService.acknowledgeAlert(alertId);
      loadAlerts();
    } catch (error) {
      console.error('Error acknowledging alert:', error);
    }
  };

  const handleResolve = async (alertId) => {
    try {
      await alertService.resolveAlert(alertId);
      loadAlerts();
    } catch (error) {
      console.error('Error resolving alert:', error);
    }
  };

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#ff4444',
      high: '#ff8800',
      medium: '#ffbb00',
      low: '#4488ff'
    };
    return colors[severity] || '#999';
  };

  return (
    <div className="alerts-page">
      <header className="page-header">
        <h2>Security Alerts</h2>
        <div className="filter-buttons">
          <button 
            className={`filter-btn ${filter === 'open' ? 'active' : ''}`}
            onClick={() => setFilter('open')}
          >
            Open
          </button>
          <button 
            className={`filter-btn ${filter === 'acknowledged' ? 'active' : ''}`}
            onClick={() => setFilter('acknowledged')}
          >
            Acknowledged
          </button>
          <button 
            className={`filter-btn ${filter === 'resolved' ? 'active' : ''}`}
            onClick={() => setFilter('resolved')}
          >
            Resolved
          </button>
          <button 
            className={`filter-btn ${filter === null ? 'active' : ''}`}
            onClick={() => setFilter(null)}
          >
            All
          </button>
        </div>
      </header>

      {loading ? (
        <div className="loading">Loading alerts...</div>
      ) : alerts.length === 0 ? (
        <div className="no-alerts">No alerts found</div>
      ) : (
        <div className="alerts-table">
          <table>
            <thead>
              <tr>
                <th>Type</th>
                <th>Severity</th>
                <th>Source IP</th>
                <th>Destination</th>
                <th>Description</th>
                <th>Status</th>
                <th>Time</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map(alert => (
                <tr key={alert.id}>
                  <td>
                    <strong>{alert.alert_type.toUpperCase()}</strong>
                  </td>
                  <td>
                    <span 
                      className={`severity-badge ${alert.severity}`}
                      style={{ backgroundColor: getSeverityColor(alert.severity) }}
                    >
                      {alert.severity.toUpperCase()}
                    </span>
                  </td>
                  <td>{alert.prediction?.src_ip}</td>
                  <td>{alert.prediction?.dst_ip}:{alert.prediction?.dst_port}</td>
                  <td className="description">{alert.description}</td>
                  <td>
                    <span className={`status ${alert.status}`}>
                      {alert.status}
                    </span>
                  </td>
                  <td className="timestamp">
                    {new Date(alert.created_at).toLocaleString()}
                  </td>
                  <td className="actions">
                    {alert.status === 'open' && (
                      <button 
                        className="action-btn ack-btn"
                        onClick={() => handleAcknowledge(alert.id)}
                      >
                        Ack
                      </button>
                    )}
                    <button 
                      className="action-btn resolve-btn"
                      onClick={() => handleResolve(alert.id)}
                    >
                      Resolve
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
