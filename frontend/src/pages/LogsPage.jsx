import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import './LogsPage.css';

export default function LogsPage() {
  const { user } = useAuth();
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  if (!user || user.role !== 'admin') {
    return (
      <div className="logs-page">
        <div className="access-denied">
          <h2>Access Denied</h2>
          <p>Only administrators can view encrypted logs.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="logs-page">
      <header className="page-header">
        <h2>Encrypted Audit Logs</h2>
        <p className="subtitle">Admin Only - Decrypted on-demand</p>
      </header>

      <div className="logs-info">
        <div className="info-box">
          <h3>🔐 Encryption Details</h3>
          <ul>
            <li>Algorithm: AES-256 with Fernet</li>
            <li>Stored: Encrypted IP addresses and attack types</li>
            <li>Decryption: On-demand by administrators only</li>
            <li>Retention: 90 days</li>
          </ul>
        </div>
      </div>

      {message && <div className="message">{message}</div>}

      <div className="logs-placeholder">
        <p>📊 Encrypted logs will be displayed here</p>
        <p>Note: Logs are decrypted only when viewed by authorized administrators</p>
      </div>
    </div>
  );
}
