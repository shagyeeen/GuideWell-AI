export default function Footer() {
    return (
        <footer className="footer">
            <div className="container">
                <div className="footer-content">
                    <div className="footer-brand">
                        <a href="#" className="logo">
                            <div className="logo-icon">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <path d="M12 2C12 2 6 8.5 6 13a6 6 0 0 0 12 0c0-4.5-6-11-6-11z" />
                                    <circle cx="12" cy="13" r="2" fill="currentColor" />
                                </svg>
                            </div>
                            <div className="logo-text">
                                <span className="logo-name">GuideWell<span>AI</span></span>
                            </div>
                        </a>
                        <p>
                            Free, AI-powered groundwater intelligence for communities.
                            Making water data accessible to everyone.
                        </p>
                    </div>

                    <div className="footer-section">
                        <h4>Platform</h4>
                        <ul className="footer-links">
                            <li><a href="#dashboard">Dashboard</a></li>
                            <li><a href="#features">Features</a></li>
                            <li><a href="#about">About</a></li>
                        </ul>
                    </div>

                    <div className="footer-section">
                        <h4>Resources</h4>
                        <ul className="footer-links">
                            <li><a href="#">Data Sources</a></li>
                            <li><a href="#">API Docs</a></li>
                            <li><a href="#">Research</a></li>
                        </ul>
                    </div>

                    <div className="footer-section">
                        <h4>Legal</h4>
                        <ul className="footer-links">
                            <li><a href="#">Privacy Policy</a></li>
                            <li><a href="#">Terms of Use</a></li>
                            <li><a href="#">Data Policy</a></li>
                        </ul>
                    </div>
                </div>

                <div className="footer-bottom">
                    <p>© 2024 GuideWell AI. Open source & free for all.</p>
                </div>
            </div>
        </footer>
    )
}
