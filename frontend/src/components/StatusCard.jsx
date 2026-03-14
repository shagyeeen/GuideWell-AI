export default function StatusCard({ summary, loading, data }) {
    if (loading) {
        return (
            <div className="status-card">
                <div className="status-header">
                    <div className="skeleton skeleton-title" style={{ width: '60%' }}></div>
                    <div className="skeleton" style={{ width: 100, height: 28 }}></div>
                </div>
                <div className="status-metrics">
                    {[1, 2, 3, 4].map(i => (
                        <div key={i} className="metric-item">
                            <div className="skeleton skeleton-text" style={{ width: '40%' }}></div>
                            <div className="skeleton" style={{ width: '60%', height: 32 }}></div>
                        </div>
                    ))}
                </div>
            </div>
        )
    }

    const status = summary?.status || { color: 'yellow', label: 'Loading...', description: '' }

    return (
        <div className="status-card">
            <div className="status-header">
                <h3 className="status-title">Groundwater Status</h3>
                <div className={`status-indicator ${status.color}`}>
                    <span className="status-indicator-dot"></span>
                    <span>{status.label}</span>
                </div>
            </div>

            <div className="status-metrics">
                <div className="metric-item">
                    <div className="metric-label">Water Level</div>
                    <div className="metric-value">
                        {summary?.avg_water_level?.toFixed(1) || '--'}
                        <span> mbgl</span>
                    </div>
                </div>

                <div className="metric-item">
                    <div className="metric-label">pH Level</div>
                    <div className="metric-value">
                        {summary?.avg_ph?.toFixed(1) || '--'}
                    </div>
                </div>

                <div className="metric-item">
                    <div className="metric-label">Water Quality</div>
                    <div className="metric-value">
                        {summary?.dominant_quality || '--'}
                    </div>
                </div>

                <div className="metric-item">
                    <div className="metric-label">Locations</div>
                    <div className="metric-value">
                        {summary?.total_locations || '--'}
                    </div>
                </div>
            </div>

            {status.description && (
                <div className="status-description">
                    <p>{status.description}</p>
                </div>
            )}
        </div>
    )
}
