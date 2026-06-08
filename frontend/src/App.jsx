import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthContext } from './context/AuthContext';
import { authService } from './services/authService';
import Sidebar from './components/Sidebar';
import DashboardPage from './pages/DashboardPage';
import AlertsPage from './pages/AlertsPage';
import LogsPage from './pages/LogsPage';
import './App.css';

function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('access_token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      fetchCurrentUser();
    } else {
      // Auto-login bypass since login page was removed
      autoLogin();
    }
  }, [token]);

  const autoLogin = async () => {
    try {
      const response = await authService.login('admin', 'admin@123');
      handleLogin(response);
    } catch (error) {
      console.error('Auto-login failed, ensure backend is running and admin user exists:', error);
      setLoading(false);
    }
  };

  const fetchCurrentUser = async () => {
    try {
      const response = await authService.getCurrentUser(token);
      setUser(response);
    } catch (error) {
      console.error('Error fetching user:', error);
      setToken(null);
      localStorage.removeItem('access_token');
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = (userData) => {
    setUser(userData.user);
    setToken(userData.access_token);
    localStorage.setItem('access_token', userData.access_token);
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading application...</p>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={{ user, token, onLogin: handleLogin }}>
      <Router>
        {token ? (
          <div className="app-container">
            <Sidebar user={user} />
            <main className="main-content">
              <Routes>
                <Route path="/dashboard" element={<DashboardPage />} />
                <Route path="/alerts" element={<AlertsPage />} />
                <Route path="/logs" element={<LogsPage />} />
                <Route path="/" element={<Navigate to="/dashboard" />} />
                <Route path="*" element={<Navigate to="/dashboard" />} />
              </Routes>
            </main>
          </div>
        ) : (
          <div className="loading-container">
            <p>Unable to connect to backend service. Please ensure the backend is running.</p>
          </div>
        )}
      </Router>
    </AuthContext.Provider>
  );
}

export default App;
