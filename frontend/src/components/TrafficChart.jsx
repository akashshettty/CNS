import React, { useRef, useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Filler, Tooltip, Legend } from 'chart.js';
import { Line, Bar } from 'react-chartjs-2';
import './TrafficChart.css';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Filler, Tooltip, Legend);

ChartJS.defaults.color = '#64748b';
ChartJS.defaults.borderColor = 'rgba(255,255,255,0.05)';
ChartJS.defaults.plugins.legend.labels.color = '#94a3b8';

export default function TrafficChart({ data }) {
  const chartRef1 = useRef(null);
  const chartRef2 = useRef(null);
  const [gradient1, setGradient1] = useState(null);
  const [gradient2, setGradient2] = useState(null);
  const [barGradient, setBarGradient] = useState(null);

  useEffect(() => {
    // Area Chart Gradients
    const chart1 = chartRef1.current;
    if (chart1) {
      const ctx = chart1.ctx;
      const g1 = ctx.createLinearGradient(0, 0, 0, 300);
      g1.addColorStop(0, 'rgba(236, 72, 153, 0.5)'); // Pink
      g1.addColorStop(1, 'rgba(236, 72, 153, 0.0)');
      setGradient1(g1);

      const g2 = ctx.createLinearGradient(0, 0, 0, 300);
      g2.addColorStop(0, 'rgba(234, 179, 8, 0.5)'); // Yellow
      g2.addColorStop(1, 'rgba(234, 179, 8, 0.0)');
      setGradient2(g2);
    }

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

  // Mock timeline data to simulate the area chart in the screenshot
  const timelineLabels = ['May 15', 'May 18', 'May 22', 'May 28', 'Jun 1', 'Jun 5', 'Jun 10', 'Jun 15', 'Jun 20'];
  const areaData = {
    labels: timelineLabels,
    datasets: [
      {
        label: 'High Risk (Malicious)',
        data: [12, 10, 8, 6, 4, 3, 2, 4, 6],
        borderColor: '#ec4899',
        backgroundColor: gradient1 || 'rgba(236,72,153,0.5)',
        fill: true,
        tension: 0.4,
        pointRadius: 0
      },
      {
        label: 'Medium Risk (Suspicious)',
        data: [4, 5, 6, 8, 10, 11, 10, 8, 9],
        borderColor: '#eab308',
        backgroundColor: gradient2 || 'rgba(234,179,8,0.5)',
        fill: true,
        tension: 0.4,
        pointRadius: 0
      }
    ]
  };

  const areaOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 6, font: { size: 11 } } },
      tooltip: { mode: 'index', intersect: false, backgroundColor: '#161616', titleColor: '#fff', bodyColor: '#ccc', borderColor: 'rgba(255,255,255,0.1)', borderWidth: 1 }
    },
    scales: {
      x: { grid: { color: 'rgba(255,255,255,0.03)', borderDash: [5, 5] }, ticks: { maxTicksLimit: 5 } },
      y: { grid: { color: 'rgba(255,255,255,0.03)', borderDash: [5, 5] }, min: 0, max: 16 }
    }
  };

  // Map real severity data to the bar chart
  const severity = data?.alerts_by_severity || {};
  const barData = {
    labels: ['Critical', 'High', 'Medium', 'Low'],
    datasets: [
      {
        label: 'Alert Frequency',
        data: [severity.critical || 0, severity.high || 0, severity.medium || 0, severity.low || 0],
        backgroundColor: barGradient || '#ec4899',
        borderRadius: 4,
        barPercentage: 0.7
      }
    ]
  };

  const barOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 6, font: { size: 11 } } },
      tooltip: { backgroundColor: '#161616', titleColor: '#fff', bodyColor: '#ccc', borderColor: 'rgba(255,255,255,0.1)', borderWidth: 1 }
    },
    scales: {
      x: { grid: { display: false } },
      y: { grid: { color: 'rgba(255,255,255,0.03)', borderDash: [5, 5] }, min: 0 }
    }
  };

  return (
    <div className="charts-wrapper">
      <div className="chart-panel">
        <h3 className="chart-title">Threat Escalation Timeline</h3>
        <div className="chart-canvas-container">
          <Line ref={chartRef1} data={areaData} options={areaOptions} />
        </div>
      </div>
      <div className="chart-panel">
        <h3 className="chart-title">Escalation Pattern Analysis</h3>
        <div className="chart-canvas-container">
          <Bar ref={chartRef2} data={barData} options={barOptions} />
        </div>
      </div>
    </div>
  );
}
