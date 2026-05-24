import React from 'react';
import { Bar, Doughnut, Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import './TrafficChart.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

export default function TrafficChart({ data }) {
  // Prediction breakdown
  const predictionData = {
    labels: ['Benign', 'Malicious'],
    datasets: [{
      data: [data.summary.benign, data.summary.malicious],
      backgroundColor: ['#4CAF50', '#FF5252'],
      borderColor: ['#2E7D32', '#C62828'],
      borderWidth: 2
    }]
  };

  // Protocol breakdown
  const protocolData = {
    labels: Object.keys(data.protocols),
    datasets: [{
      label: 'Packets by Protocol',
      data: Object.values(data.protocols),
      backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0'],
      borderColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0'],
      borderWidth: 1
    }]
  };

  // Alert severity
  const severityData = {
    labels: ['Critical', 'High', 'Medium', 'Low'],
    datasets: [{
      label: 'Alerts by Severity',
      data: [
        data.alerts_by_severity.critical,
        data.alerts_by_severity.high,
        data.alerts_by_severity.medium,
        data.alerts_by_severity.low
      ],
      backgroundColor: ['#FF4444', '#FF8800', '#FFBB00', '#4488FF'],
      borderColor: ['#CC0000', '#CC6600', '#CC9900', '#0055CC'],
      borderWidth: 1
    }]
  };

  return (
    <div className="charts-container">
      <div className="chart-box">
        <h3>Traffic Classification</h3>
        <Doughnut data={predictionData} options={{ maintainAspectRatio: true }} />
      </div>
      
      <div className="chart-box">
        <h3>Protocol Distribution</h3>
        <Bar data={protocolData} options={{ indexAxis: 'y' }} />
      </div>
      
      <div className="chart-box">
        <h3>Alert Severity</h3>
        <Bar data={severityData} />
      </div>
    </div>
  );
}
