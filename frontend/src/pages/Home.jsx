import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Home.css";

function Home() {
  const navigate = useNavigate();
  const [activeStep, setActiveStep] = useState(0);

  const steps = [
    {
      num: "01",
      title: "Enter Your Profile",
      desc: "Share your education, CGPA, technical skills, general skills, and career interests in our structured assessment form."
    },
    {
      num: "02",
      title: "AI-ML Analysis",
      desc: "Our machine learning model evaluates your profile across 14+ career paths and calculates personalized match scores."
    },
    {
      num: "03",
      title: "Explore Your Roadmap",
      desc: "Get your top career match along with curated study links, YouTube resources, certifications, and an interactive checklist."
    }
  ];

  const highlights = [
    { label: "Career Paths", value: "14+" },
    { label: "AI Powered", value: "ML Engine" },
    { label: "Learning Guides", value: "Interactive" },
    { label: "Cost", value: "100% Free" }
  ];

  return (
    <div className="home-page">
      {/* Ambient background glow */}
      <div className="home-orb home-orb-1"></div>
      <div className="home-orb home-orb-2"></div>

      {/* Navbar */}
      <header className="home-navbar">
        <div className="home-brand" onClick={() => navigate("/")}>
          <span className="home-brand-icon">🎓</span>
          <span>AI Career Recommendation System</span>
        </div>

        <nav className="home-nav-links">
          <button className="home-nav-btn active" onClick={() => navigate("/")}>
            Home
          </button>
          <button className="home-nav-btn" onClick={() => navigate("/about")}>
            About
          </button>
          <button className="home-nav-cta" onClick={() => navigate("/form")}>
            Start Assessment
          </button>
        </nav>
      </header>

      <main className="home-container">
        {/* Hero Section */}
        <section className="home-hero">
          <div className="home-badge">✦ AI & Machine Learning Career Guidance</div>
          <h1>
            Discover the Right Career Path <span>for Your Future</span>
          </h1>
          <p className="home-subtitle">
            Unsure which career fits your skills and academic background? Our
            AI-powered system analyzes your education, technical abilities, and
            strengths to recommend your ideal career—complete with a step-by-step
            learning roadmap.
          </p>

          <div className="home-hero-actions">
            <button
              className="home-btn-primary"
              onClick={() => navigate("/form")}
            >
              Get Career Recommendation <span>→</span>
            </button>
            <button
              className="home-btn-secondary"
              onClick={() => navigate("/about")}
            >
              Learn More About Project
            </button>
          </div>

          {/* Quick Stats Strip */}
          <div className="home-stats">
            {highlights.map((item, idx) => (
              <div className="home-stat-card" key={idx}>
                <strong>{item.value}</strong>
                <span>{item.label}</span>
              </div>
            ))}
          </div>
        </section>

        {/* Interactive Guidelines / How It Works */}
        <section className="home-guide-section">
          <div className="home-section-header">
            <span className="home-section-tag">HOW IT WORKS</span>
            <h2>Three Simple Steps to Your Career Plan</h2>
            <p>Click any step below to see what happens during your assessment.</p>
          </div>

          <div className="home-steps-grid">
            {steps.map((step, idx) => (
              <div
                key={idx}
                className={`home-step-card ${activeStep === idx ? "active" : ""}`}
                onClick={() => setActiveStep(idx)}
              >
                <div className="home-step-num">{step.num}</div>
                <h3>{step.title}</h3>
                <p>{step.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Bottom CTA Banner */}
        <section className="home-cta-banner">
          <div>
            <h2>Ready to find your best-fit career?</h2>
            <p>
              It takes less than 2 minutes to fill out your skills and get your
              personalized AI recommendation.
            </p>
          </div>
          <button
            className="home-btn-primary"
            onClick={() => navigate("/form")}
          >
            Start Career Form <span>→</span>
          </button>
        </section>
      </main>
    </div>
  );
}

export default Home;