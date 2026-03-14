export default function LocationSearch({ districts, selectedDistrict, onDistrictChange, userLocation, detectedCity }) {
    return (
        <div className="location-search">
            <div className="search-container">
                <svg className="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" />
                    <circle cx="12" cy="10" r="3" />
                </svg>

                <select
                    className="search-select"
                    value={selectedDistrict}
                    onChange={(e) => onDistrictChange(e.target.value)}
                >
                    {districts.length > 0 ? (
                        districts.map(district => (
                            <option key={district} value={district}>
                                {district}
                            </option>
                        ))
                    ) : (
                        <>
                            <option value="Coimbatore">Coimbatore</option>
                            <option value="Chennai">Chennai</option>
                            <option value="Madurai">Madurai</option>
                            <option value="Salem">Salem</option>
                            <option value="Tiruchirappalli">Tiruchirappalli</option>
                        </>
                    )}
                </select>

                <svg className="search-dropdown-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M6 9l6 6 6-6" />
                </svg>
            </div>

            {userLocation && (
                <p className="location-info">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <circle cx="12" cy="12" r="10" />
                        <path d="M12 8v4l3 3" />
                    </svg>
                    Location detected {detectedCity ? `in ${detectedCity}` : ''} • Showing data for {selectedDistrict}
                </p>
            )}
        </div>
    )
}
