import React from 'react';
import './AlertCard.css';

const SEVERITY_COLORS = {
  critical: '#ef4444',
  high: '#f59e0b',
  medium: '#eab308',
  low: '#6366f1',
};

export default function AlertCard({ alert }) {
  const color = SEVERITY_COLORS[alert.severity] || '#64748b';
  const time = new Date(alert.created_at).toLocaleString();

  return (
    <div className={`alert-card ${alert.severity}`} style={{ borderLeftColor: color }}>
      <div className="alert-severity" style={{ background: color }} />

      <div className="alert-content">
        <div className="alert-title">
          {alert.alert_type?.toUpperCase()} — {alert.description}
        </div>
        <div className="alert-meta">
          {alert.prediction?.src_ip && (
            <>
              {alert.prediction.src_ip}:{alert.prediction.src_port}
              {' → '}
              {alert.prediction.dst_ip}:{alert.prediction.dst_port}
              {' · '}
            </>
          )}
          <span style={{
            display: 'inline-block',
            background: alert.status === 'open' ? 'rgba(239,68,68,0.15)' : 'rgba(34,197,94,0.12)',
            color: alert.status === 'open' ? '#f87171' : '#22c55e',
            padding: '1px 8px', borderRadius: '99px', fontSize: '0.7rem', fontWeight: 700,
            textTransform: 'capitalize',
          }}>
            {alert.status}
          </span>
        </div>
      </div>

      <div className="alert-time">{time}</div>
    </div>
  );
}
