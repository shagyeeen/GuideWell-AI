export default function HeroSection() {
    return (
        <section className="hero">
            <div className="hero-content">
                <div className="hero-badge">
                    <span className="hero-badge-dot"></span>
                    <span>AI-Powered • Free Forever</span>
                </div>

                <h1 className="hero-title">
                    Guiding Communities with<br />
                    Groundwater Intelligence
                </h1>

                <p className="hero-subtitle">
                    Understand your local groundwater status, get AI-powered insights,
                    and learn how to protect this vital resource. Free for everyone.
                </p>

                <div className="hero-cta">
                    <a href="#chat" className="btn btn-primary">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                        </svg>
                        Ask AI Now
                    </a>
                    <a href="#dashboard" className="btn btn-secondary">
                        View Dashboard
                    </a>
                </div>
            </div>

            <div className="hero-water-animation">
                <div className="wave"></div>
                <div className="wave"></div>
            </div>
        </section>
    )
}
