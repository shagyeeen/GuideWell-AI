import { useState, useEffect } from 'react'
import Header from './components/Header'
import HeroSection from './components/HeroSection'
import StatusCard from './components/StatusCard'
import TrendChart from './components/TrendChart'
import LocationSearch from './components/LocationSearch'
import ChatBot from './components/ChatBot'
import Footer from './components/Footer'
import { getGroundwaterByDistrict, getDistrictSummary, getTrends, getDistricts } from './services/api'

function App() {
    const [selectedDistrict, setSelectedDistrict] = useState('Coimbatore')
    const [groundwaterData, setGroundwaterData] = useState(null)
    const [summary, setSummary] = useState(null)
    const [trends, setTrends] = useState(null)
    const [districts, setDistricts] = useState([])
    const [loading, setLoading] = useState(true)
    const [userLocation, setUserLocation] = useState(null)
    const [detectedCity, setDetectedCity] = useState(null)
    const [isAutoDetected, setIsAutoDetected] = useState(false)

    // Get user location on mount
    useEffect(() => {
        if (navigator.geolocation && !isAutoDetected) {
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    const coords = {
                        lat: position.coords.latitude,
                        lng: position.coords.longitude
                    };
                    setUserLocation(coords);

                    try {
                        // 1. Get nearest data from backend
                        const api = await import('./services/api');
                        const nearestData = await api.getByCoordinates(coords.lat, coords.lng);

                        if (nearestData && nearestData.district) {
                            setSelectedDistrict(nearestData.district);
                            setIsAutoDetected(true);
                        }

                        // 2. Get city name for display using Nominatim
                        const response = await fetch(`https://nominatim.openstreetmap.org/reverse?lat=${coords.lat}&lon=${coords.lng}&format=json`);
                        const geoData = await response.json();
                        if (geoData && geoData.address) {
                            const city = geoData.address.city || geoData.address.town || geoData.address.village || geoData.address.suburb;
                            if (city) setDetectedCity(city);
                        }
                    } catch (error) {
                        console.error('Error in auto-detection:', error);
                    }
                },
                (error) => {
                    console.log('Location access denied:', error)
                }
            )
        }
    }, [])

    // Fetch districts list
    useEffect(() => {
        const fetchDistricts = async () => {
            try {
                const data = await getDistricts()
                setDistricts(data)
            } catch (error) {
                console.error('Error fetching districts:', error)
                // Set default districts
                setDistricts(['Coimbatore', 'Chennai', 'Madurai', 'Salem', 'Tiruchirappalli'])
            }
        }
        fetchDistricts()
    }, [])

    // Fetch data when district changes
    useEffect(() => {
        const fetchData = async () => {
            setLoading(true)
            try {
                const [gwData, summaryData, trendsData] = await Promise.all([
                    getGroundwaterByDistrict(selectedDistrict),
                    getDistrictSummary(selectedDistrict),
                    getTrends(selectedDistrict)
                ])
                setGroundwaterData(gwData)
                setSummary(summaryData)
                setTrends(trendsData)
            } catch (error) {
                console.error('Error fetching data:', error)
                // Set fallback data for demo
                setGroundwaterData([])
                setSummary({
                    district: selectedDistrict,
                    total_locations: 0,
                    avg_water_level: 12.5,
                    avg_ph: 7.0,
                    dominant_scenario: 'Semi-Critical',
                    dominant_quality: 'Good',
                    status: {
                        color: 'yellow',
                        label: 'Semi-Critical',
                        description: 'Groundwater needs monitoring'
                    }
                })
                setTrends({
                    district: selectedDistrict,
                    trends: [
                        { year: 2018, water_level: 10.2 },
                        { year: 2019, water_level: 11.1 },
                        { year: 2020, water_level: 11.8 },
                        { year: 2021, water_level: 12.3 },
                        { year: 2022, water_level: 12.7 },
                        { year: 2023, water_level: 13.1 }
                    ],
                    overall_trend: 'Declining',
                    recommendation: 'Water levels are declining. Consider implementing conservation measures.'
                })
            } finally {
                setLoading(false)
            }
        }

        if (selectedDistrict) {
            fetchData()
        }
    }, [selectedDistrict])

    return (
        <div className="app">
            <Header />

            <main className="main-content">
                <HeroSection />

                {/* AI Chat Section - Main Feature */}
                <section className="chat-section" id="chat">
                    <div className="container">
                        <div className="section-header">
                            <h2 className="section-title">Ask GuideWell AI</h2>
                            <p className="section-subtitle">
                                Get instant answers about groundwater in your area
                            </p>
                        </div>

                        <div className="chat-main-container">
                            <div className="chat-sidebar">
                                <LocationSearch
                                    districts={districts}
                                    selectedDistrict={selectedDistrict}
                                    onDistrictChange={setSelectedDistrict}
                                    userLocation={userLocation}
                                    detectedCity={detectedCity}
                                />

                                <div className="quick-stats">
                                    <h4>Current Status: {selectedDistrict}</h4>
                                    {summary && (
                                        <div className="quick-stats-grid">
                                            <div className={`quick-stat-item ${summary.status?.color || 'yellow'}`}>
                                                <span className="stat-label">Status</span>
                                                <span className="stat-value">{summary.status?.label || 'Loading...'}</span>
                                            </div>
                                            <div className="quick-stat-item">
                                                <span className="stat-label">Water Level</span>
                                                <span className="stat-value">{summary.avg_water_level}m</span>
                                            </div>
                                            <div className="quick-stat-item">
                                                <span className="stat-label">pH Level</span>
                                                <span className="stat-value">{summary.avg_ph || 7.0}</span>
                                            </div>
                                            <div className="quick-stat-item">
                                                <span className="stat-label">Quality</span>
                                                <span className="stat-value">{summary.dominant_quality || 'Good'}</span>
                                            </div>
                                        </div>
                                    )}
                                </div>

                                <div className="example-questions">
                                    <h4>Try asking:</h4>
                                    <ul>
                                        <li>💧 "What is the water level in {selectedDistrict}?"</li>
                                        <li>🔬 "Is groundwater safe to drink here?"</li>
                                        <li>🏗️ "Can I dig a borewell in my area?"</li>
                                        <li>🌧️ "How can I improve groundwater?"</li>
                                    </ul>
                                </div>
                            </div>

                            <ChatBot
                                isFullWidth={true}
                                district={selectedDistrict}
                            />
                        </div>
                    </div>
                </section>

                <section className="dashboard-section" id="dashboard">
                    <div className="container">
                        <div className="section-header">
                            <h2 className="section-title">Groundwater Dashboard</h2>
                            <p className="section-subtitle">
                                Real-time insights for your area
                            </p>
                        </div>

                        <div className="dashboard-grid">
                            <StatusCard
                                summary={summary}
                                loading={loading}
                                data={groundwaterData}
                            />

                            <TrendChart
                                trends={trends}
                                loading={loading}
                                district={selectedDistrict}
                            />
                        </div>
                    </div>
                </section>

                <section className="features-section" id="features">
                    <div className="container">
                        <h2 className="section-title">Why GuideWell AI?</h2>
                        <div className="features-grid">
                            <div className="feature-card">
                                <div className="feature-icon">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" />
                                        <circle cx="12" cy="10" r="3" />
                                    </svg>
                                </div>
                                <h3>Location-Based</h3>
                                <p>Get accurate groundwater data specific to your area with GPS auto-detection</p>
                            </div>

                            <div className="feature-card">
                                <div className="feature-icon">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10 10-4.5 10-10S17.5 2 12 2z" />
                                        <path d="M12 8v8M8 12h8" />
                                    </svg>
                                </div>
                                <h3>Free Forever</h3>
                                <p>No login required, no hidden charges. Water intelligence for everyone</p>
                            </div>

                            <div className="feature-card">
                                <div className="feature-icon">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                                    </svg>
                                </div>
                                <h3>AI-Powered Chat</h3>
                                <p>Ask questions in simple language and get helpful, accurate answers</p>
                            </div>

                            <div className="feature-card">
                                <div className="feature-icon">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                        <path d="M3 3v18h18" />
                                        <path d="M18.7 8l-5.1 5.2-2.8-2.7L7 14.3" />
                                    </svg>
                                </div>
                                <h3>Trend Analysis</h3>
                                <p>Visualize historical data and understand groundwater patterns</p>
                            </div>
                        </div>
                    </div>
                </section>
            </main>

            <Footer />
        </div>
    )
}

export default App
