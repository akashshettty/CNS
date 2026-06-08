import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import './Sidebar.css';

export default function Sidebar({ user }) {
  const navigate = useNavigate();

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="logo-icon">🛡️</div>
        <div className="logo-text">
          <h2>IDSPredict</h2>
          <p>Threat Management</p>
        </div>
      </div>

      <div className="sidebar-menu-label">MAIN MENU</div>

      <nav className="sidebar-nav">
        <NavLink to="/dashboard" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <span className="nav-icon">📊</span>
          Overview
        </NavLink>
        <NavLink to="/alerts" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <span className="nav-icon">🚨</span>
          Risk Intelligence
        </NavLink>
        <NavLink to="/logs" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <span className="nav-icon">📝</span>
          Traffic Logs
        </NavLink>
      </nav>

      <div className="sidebar-bottom">
        <button className="nav-item">
          <span className="nav-icon">⚙️</span>
          Settings
        </button>

        <div className="premium-card">
          <div className="premium-header">
            <span className="bolt">⚡</span> PREMIUM
          </div>
          <p>AI-powered threat prediction, risk assessment, and proactive network management.</p>
        </div>
      </div>
    </aside>
  );
}
