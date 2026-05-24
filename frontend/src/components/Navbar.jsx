import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

export default function Navbar({ user, onLogout }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <div className="navbar-brand">
          <h1>🛡️ IDS System</h1>
          <p>AI-Based Network Intrusion Detection</p>
        </div>
        
        <div className="navbar-menu">
          <a href="/dashboard" className="nav-link">Dashboard</a>
          <a href="/alerts" className="nav-link">Alerts</a>
          <a href="/logs" className="nav-link">Logs</a>
        </div>
        
        <div className="navbar-user">
          <span className="user-info">
            {user && (
              <>
                <span className="username">{user.username}</span>
                <span className="role">{user.role}</span>
              </>
            )}
          </span>
          <button className="logout-btn" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}
