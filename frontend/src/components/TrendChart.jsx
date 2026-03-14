import { useEffect, useRef } from 'react'
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
} from 'chart.js'
import { Line } from 'react-chartjs-2'

// Register ChartJS components
ChartJS.register(
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
)

export default function TrendChart({ trends, loading, district }) {
    const chartRef = useRef(null)

    if (loading) {
        return (
            <div className="trend-card">
                <div className="trend-header">
                    <div className="skeleton skeleton-title" style={{ width: '50%' }}></div>
                    <div className="skeleton" style={{ width: 100, height: 28 }}></div>
                </div>
                <div className="skeleton skeleton-card" style={{ height: 280 }}></div>
            </div>
        )
    }

    const trendData = trends?.trends || [
        { year: 2018, water_level: 10.2 },
        { year: 2019, water_level: 11.1 },
        { year: 2020, water_level: 11.8 },
        { year: 2021, water_level: 12.3 },
        { year: 2022, water_level: 12.7 },
        { year: 2023, water_level: 13.1 },
        { year: 2024, water_level: 13.5 },
        { year: 2025, water_level: 13.9 }
    ]

    const isImproving = trends?.overall_trend === 'Increasing'
    const isStable = trends?.overall_trend === 'Stable'

    const chartData = {
        labels: trendData.map(d => d.year.toString()),
        datasets: [
            {
                label: 'Water Level (mbgl)',
                data: trendData.map(d => d.water_level),
                fill: true,
                borderColor: isImproving ? '#22c55e' : isStable ? '#eab308' : '#ef4444',
                backgroundColor: isImproving
                    ? 'rgba(34, 197, 94, 0.1)'
                    : isStable
                        ? 'rgba(234, 179, 8, 0.1)'
                        : 'rgba(239, 68, 68, 0.1)',
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6,
                pointBackgroundColor: isImproving ? '#22c55e' : isStable ? '#eab308' : '#ef4444',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }
        ]
    }

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false
            },
            tooltip: {
                backgroundColor: '#1f2937',
                titleColor: '#fff',
                bodyColor: '#9ca3af',
                borderColor: 'rgba(255,255,255,0.1)',
                borderWidth: 1,
                padding: 12,
                displayColors: false,
                callbacks: {
                    title: (items) => `Year ${items[0].label}`,
                    label: (item) => `Water Level: ${item.raw.toFixed(1)} mbgl`
                }
            }
        },
        scales: {
            x: {
                grid: {
                    color: 'rgba(255,255,255,0.05)',
                    drawBorder: false
                },
                ticks: {
                    color: '#9ca3af',
                    font: { size: 11 }
                }
            },
            y: {
                reverse: true, // Higher value = deeper = shown lower
                grid: {
                    color: 'rgba(255,255,255,0.05)',
                    drawBorder: false
                },
                ticks: {
                    color: '#9ca3af',
                    font: { size: 11 },
                    callback: (value) => `${value} mbgl`
                }
            }
        }
    }

    return (
        <div className="trend-card">
            <div className="trend-header">
                <h3 className="trend-title">Historical Trend - {district}</h3>
                <div className={`trend-badge ${isImproving ? 'improving' : isStable ? 'stable' : ''}`}>
                    {isImproving ? (
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M23 6l-9.5 9.5-5-5L1 18" />
                            <path d="M17 6h6v6" />
                        </svg>
                    ) : isStable ? (
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M5 12h14" />
                        </svg>
                    ) : (
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M23 18l-9.5-9.5-5 5L1 6" />
                            <path d="M17 18h6v-6" />
                        </svg>
                    )}
                    <span>{trends?.overall_trend || 'Declining'}</span>
                </div>
            </div>

            <div className="chart-container">
                <Line ref={chartRef} data={chartData} options={chartOptions} />
            </div>

            {trends?.recommendation && (
                <div className="trend-recommendation">
                    <strong>💡 Recommendation:</strong> {trends.recommendation}
                </div>
            )}
        </div>
    )
}
