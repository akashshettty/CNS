import React, { useState, useEffect } from 'react';
import { apiService } from '../services/apiService';
import './ModeToggle.css';

function ModeToggle() {
  const [currentMode, setCurrentMode] = useState('dataset_simulation');
  const [isActive, setIsActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [modeStats, setModeStats] = useState(null);
  const [generationRate, setGenerationRate] = useState(10);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  useEffect(() => {
    fetchTrafficMode();
    const interval = setInterval(fetchTrafficMode, 3000);
    return () => clearInterval(interval);
  }, []);

  const fetchTrafficMode = async () => {
    try {
      const response = await apiService.get('/api/traffic/status');
      setCurrentMode(response.data.current_mode);
      setIsActive(response.data.is_active);
      setModeStats(response.data.mode_stats);
    } catch (err) {
      // Silently fail on polling errors
    }
  };

  const switchMode = async (newMode) => {
    if (isActive) return; // Can't switch while running
    setLoading(true);
    setError(null);
    setSuccess(null);
    try {
      const response = await apiService.post('/api/traffic/mode/switch', { mode: newMode });
      if (response.data.success) {
        setCurrentMode(newMode);
      } else {
        setError(response.data.error || 'Failed to switch mode');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Error switching mode');
    } finally {
      setLoading(false);
    }
  };

  const startTraffic = async () => {
    setLoading(true);
    setError(null);
    setSuccess(null);
    try {
      const response = await apiService.post('/api/traffic/start', {});
      if (response.data.success) {
        setIsActive(true);
        setSuccess(`✓ Traffic generated & saved to database!`);
        setTimeout(() => setSuccess(null), 4000);
        // Auto-refresh stats
        setTimeout(fetchTrafficMode, 500);
      } else {
        setError(response.data.error || 'Failed to start traffic');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Error starting traffic');
    } finally {
      setLoading(false);
    }
  };

  const stopTraffic = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiService.post('/api/traffic/stop', {});
      if (response.data.success) {
        setIsActive(false);
        setSuccess('Traffic generation stopped');
        setTimeout(() => setSuccess(null), 3000);
      } else {
        setError(response.data.error || 'Failed to stop traffic');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Error stopping traffic');
    } finally {
      setLoading(false);
    }
  };

  const updateGenerationRate = async () => {
    setLoading(true);
    try {
      const response = await apiService.post('/api/traffic/rate', {
        rate: parseInt(generationRate)
      });
      if (response.data.success) {
        setSuccess('Rate updated');
        setTimeout(() => setSuccess(null), 2000);
      }
    } catch (err) {
      setError('Error updating rate');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mode-toggle-container">
      <div className="mode-header">
        <h2>🔄 Traffic Mode</h2>
        <div className={`status-badge ${isActive ? 'active' : 'inactive'}`}>
          {isActive ? '● Active' : '○ Inactive'}
        </div>
      </div>

      {/* Live capture notice for real-time mode */}
      {currentMode === 'real_time_capture' && (
        <div style={{
          background: 'rgba(34,197,94,0.1)',
          border: '1px solid rgba(34,197,94,0.3)',
          borderRadius: '8px',
          padding: '10px 14px',
          fontSize: '0.82rem',
          color: '#22c55e',
          lineHeight: '1.5',
        }}>
          ✅ <strong>Npcap is installed.</strong> Real-time capture is active and will sniff live traffic from your network interfaces to detect threats using the IDS engine.
        </div>
      )}

      {error   && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      {/* Main Mode Selection and Controls Row */}
      <div className="mode-selection-row">
        <div className="mode-selection">
          <div className="mode-option">
            <input
              type="radio"
              id="dataset-mode"
              name="traffic-mode"
              value="dataset_simulation"
              checked={currentMode === 'dataset_simulation'}
              onChange={() => switchMode('dataset_simulation')}
              disabled={loading || isActive}
            />
            <label htmlFor="dataset-mode">
              <span className="mode-icon">📊</span>
              <div className="mode-info">
                <span className="mode-title">Dataset Simulation</span>
                <span className="mode-desc">Synthetic attacks</span>
              </div>
            </label>
          </div>

          <div className="mode-option">
            <input
              type="radio"
              id="realtime-mode"
              name="traffic-mode"
              value="real_time_capture"
              checked={currentMode === 'real_time_capture'}
              onChange={() => switchMode('real_time_capture')}
              disabled={loading || isActive}
            />
            <label htmlFor="realtime-mode">
              <span className="mode-icon">📡</span>
              <div className="mode-info">
                <span className="mode-title">Live Capture</span>
                <span className="mode-desc">Network sniff</span>
              </div>
            </label>
          </div>
        </div>

        <div className="controls">
          <button
            className="btn btn-start"
            onClick={startTraffic}
            disabled={loading}
          >
            {loading ? '⏳...' : '▶ Start'}
          </button>
          <button
            className="btn btn-stop"
            onClick={stopTraffic}
            disabled={loading || !isActive}
          >
            ⏹ Stop
          </button>
        </div>
      </div>

      {/* Config & Stats Row */}
      <div className="config-stats-row">
        {currentMode === 'dataset_simulation' && (
          <div className="rate-control">
            <label htmlFor="gen-rate">Batch Size:</label>
            <div className="rate-input-group">
              <input
                id="gen-rate"
                type="number"
                min="1"
                max="1000"
                value={generationRate}
                onChange={(e) => setGenerationRate(e.target.value)}
                disabled={loading}
              />
              <button
                className="btn btn-secondary"
                onClick={updateGenerationRate}
                disabled={loading}
              >
                Set
              </button>
            </div>
          </div>
        )}

        {modeStats && (
          <div className="stats-panel">
            <h4>Live Stats</h4>
            <div className="stats-grid">
              <div className="stat-item">
                <span className="stat-label">Packets</span>
                <span className="stat-value">{modeStats.packet_count || 0}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Rate</span>
                <span className="stat-value">{modeStats.packet_rate || 0} p/s</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Uptime</span>
                <span className="stat-value">{(modeStats.uptime_seconds || 0).toFixed(1)}s</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default ModeToggle;
