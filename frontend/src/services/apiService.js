import apiClient from './api';

// Direct axios-style client (used by ModeToggle for /api/traffic/status etc.)
export const apiService = {
  get: (url, config) => apiClient.get(url.replace('/api', ''), config),
  post: (url, data, config) => apiClient.post(url.replace('/api', ''), data, config),
  put: (url, data, config) => apiClient.put(url.replace('/api', ''), data, config),
  delete: (url, config) => apiClient.delete(url.replace('/api', ''), config),
};

export const predictionService = {
  async analyzePacct(packet) {
    try {
      const response = await apiClient.post('/predict/analyze', packet);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getPredictions(limit = 100, skip = 0) {
    try {
      const response = await apiClient.get('/predict/predictions', {
        params: { limit, skip }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getPredictionStats() {
    try {
      const response = await apiClient.get('/predict/stats');
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  }
};

export const alertService = {
  async getAlerts(limit = 100, skip = 0, status = null) {
    try {
      const response = await apiClient.get('/alerts/', {
        params: { limit, skip, status }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async acknowledgeAlert(alertId) {
    try {
      const response = await apiClient.post(`/alerts/${alertId}/acknowledge`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async resolveAlert(alertId) {
    try {
      const response = await apiClient.post(`/alerts/${alertId}/resolve`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getAlertSummary() {
    try {
      const response = await apiClient.get('/alerts/summary');
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  }
};

export const trafficService = {
  async getCaptureStatus() {
    try {
      const response = await apiClient.get('/traffic/capture/status');
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async startCapture() {
    try {
      const response = await apiClient.post('/traffic/capture/start');
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async stopCapture() {
    try {
      const response = await apiClient.post('/traffic/capture/stop');
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getPackets(count = null) {
    try {
      const response = await apiClient.get('/traffic/packets', {
        params: { count }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getTrafficStats(days = 7) {
    try {
      const response = await apiClient.get('/traffic/stats', {
        params: { days }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getTopIPs(limit = 10) {
    try {
      const response = await apiClient.get('/traffic/top-ips', {
        params: { limit }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getTopPorts(limit = 10) {
    try {
      const response = await apiClient.get('/traffic/top-ports', {
        params: { limit }
      });
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  }
};
