export default function Header() {
    return (
        <header className="header">
            <div className="container header-content">
                <a href="#" className="logo">
                    <div className="logo-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M12 2C12 2 6 8.5 6 13a6 6 0 0 0 12 0c0-4.5-6-11-6-11z" />
                            <circle cx="12" cy="13" r="2" fill="currentColor" />
                        </svg>
                    </div>
                    <div className="logo-text">
                        <span className="logo-name">GuideWell<span>AI</span></span>
                        <span className="logo-tagline">Groundwater Intelligence</span>
                    </div>
                </a>

                <nav className="nav">
                    <a href="#chat" className="nav-link">Ask AI</a>
                    <a href="#dashboard" className="nav-link">Dashboard</a>
                    <a href="#features" className="nav-link">Features</a>
                    <a href="#about" className="nav-link">About</a>
                </nav>
            </div>
        </header>
    )
}
