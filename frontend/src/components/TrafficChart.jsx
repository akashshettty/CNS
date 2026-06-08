import React, { useRef, useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Filler, Tooltip, Legend } from 'chart.js';
import { Doughnut, Bar } from 'react-chartjs-2';
import './TrafficChart.css';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Filler, Tooltip, Legend);

ChartJS.defaults.color = '#94a3b8';
ChartJS.defaults.borderColor = 'rgba(255,255,255,0.05)';
ChartJS.defaults.plugins.legend.labels.color = '#94a3b8';

export default function TrafficChart({ data }) {
  const chartRef1 = useRef(null);
  const chartRef2 = useRef(null);
  const [barGradient, setBarGradient] = useState(null);

  useEffect(() => {
    // Bar Chart Gradient
    const chart2 = chartRef2.current;
    if (chart2) {
      const ctx2 = chart2.ctx;
      const bg = ctx2.createLinearGradient(0, 0, 0, 300);
      bg.addColorStop(0, '#ec4899'); // Bright pink
      bg.addColorStop(1, '#9d174d'); // Dark pink
      setBarGradient(bg);
    }
  }, []);

  const protocols = data?.protocols || {};
  const severity  = data?.alerts_by_severity || {};
  const summary   = data?.summary || {};

  // Doughnut Chart for Traffic Classification
  const classificationData = {
    labels: ['Benign', 'Malicious'],
    datasets: [{
      data: [summary.benign || 0, summary.malicious || 0],
      backgroundColor: ['rgba(34, 197, 94, 0.8)', 'rgba(236, 72, 153, 0.8)'], // Green and Pink
      borderColor: ['#22c55e', '#ec4899'],
      borderWidth: 1,
      hoverOffset: 4,
    }],
  };

  const doughnutOptions = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: '70%',
    plugins: {
      legend: { position: 'bottom', labels: { usePointStyle: true, padding: 20, font: { size: 12 } } },
      tooltip: { backgroundColor: '#141517', titleColor: '#fff', bodyColor: '#ccc', borderColor: 'rgba(255,255,255,0.1)', borderWidth: 1 }
    }
  };

  // Bar Chart for Alert Severity
  const severityData = {
    labels: ['Critical', 'High', 'Medium', 'Low'],
    datasets: [
      {
        label: 'Alert Frequency',
        data: [severity.critical || 0, severity.high || 0, severity.medium || 0, severity.low || 0],
        backgroundColor: barGradient || '#ec4899',
        borderRadius: 4,
        barPercentage: 0.6
      }
    ]
  };

  const barOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: { backgroundColor: '#141517', titleColor: '#fff', bodyColor: '#ccc', borderColor: 'rgba(255,255,255,0.1)', borderWidth: 1 }
    },
    scales: {
      x: { grid: { display: false } },
      y: { grid: { color: 'rgba(255,255,255,0.03)', borderDash: [5, 5] }, min: 0 }
    }
  };

  return (
    <div className="charts-wrapper">
      <div className="chart-panel">
        <h3 className="chart-title">Traffic Classification</h3>
        <div className="chart-canvas-container">
          <Doughnut data={classificationData} options={doughnutOptions} />
        </div>
      </div>
      <div className="chart-panel">
        <h3 className="chart-title">Alert Severity Distribution</h3>
        <div className="chart-canvas-container">
          <Bar ref={chartRef2} data={severityData} options={barOptions} />
        </div>
      </div>
    </div>
  );
}
