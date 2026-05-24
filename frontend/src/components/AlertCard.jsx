import React from 'react';
import './AlertCard.css';

export default function AlertCard({ alert }) {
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
    <div className="alert-card" style={{ borderLeft: `4px solid ${getSeverityColor(alert.severity)}` }}>
      <div className="alert-header">
        <h4>{alert.alert_type.toUpperCase()}</h4>
        <span className={`severity-badge ${alert.severity}`}>
          {alert.severity.toUpperCase()}
        </span>
      </div>
      
      <p className="alert-description">{alert.description}</p>
      
      <div className="alert-details">
        <span className="detail">
          <strong>Source:</strong> {alert.prediction?.src_ip}:{alert.prediction?.src_port}
        </span>
        <span className="detail">
          <strong>Destination:</strong> {alert.prediction?.dst_ip}:{alert.prediction?.dst_port}
        </span>
      </div>
      
      <div className="alert-footer">
        <span className="timestamp">
          {new Date(alert.created_at).toLocaleString()}
        </span>
        <div className="alert-status">
          <span className={`status ${alert.status}`}>{alert.status}</span>
        </div>
      </div>
    </div>
  );
}
