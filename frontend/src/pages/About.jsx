import React from "react";
import { useNavigate } from "react-router-dom";
import "./About.css";

function About() {
  const navigate = useNavigate();

  return (
    <div className="about-page">
      <nav className="about-navbar">
        <div
          className="about-brand"
          onClick={() => navigate("/")}
          style={{ cursor: "pointer" }}
        >
          <span>🎓</span>
          <span className="brand-title">
            Cogni<span className="brand-accent">vance</span>
          </span>
        </div>

        <div className="about-nav-links">
          <button onClick={() => navigate("/")}>Home</button>
          <button className="active">About</button>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="about-hero">
        <div className="hero-content">
          <span className="hero-tag">SMART CAREER GUIDANCE</span>
          <h1>
            Discover Your Potential.
            <span> Find Your Career Path.</span>
          </h1>
          <p>
           Your skills and interests deserve the right direction. Explore career opportunities with personalized, data-driven guidance.
          </p>
          <button onClick={() => navigate("/")}>
            Explore Your Career <span>→</span>
          </button>
        </div>
      </section>

      {/* About Project */}
      <section className="about-section">
        <div className="section-heading">
          <span>WHO WE ARE</span>
          <h2>About Our Project</h2>
          <div className="heading-line"></div>
        </div>

        <p className="about-description">
          Cognivance is an intelligent platform designed to help students
          identify suitable career opportunities. It analyzes students'
          educational backgrounds, technical skills, interests, experience
          and personal abilities to suggest relevant career paths.

          <br /><br />

          By using Machine Learning techniques, the system aims to make
          career exploration easier, smarter and more personalized.
        </p>
      </section>

      {/* Objective */}
      <section className="objective-section">
        <div className="objective-card">
          <div className="about-icon">🎯</div>
          <h2>Our Objective</h2>
          <p>
            Our main objective is to guide students towards suitable career
            opportunities by understanding their skills, interests and
            academic profiles. We aim to simplify career decision-making
            through intelligent recommendations.
          </p>
        </div>

        <div className="objective-card">
          <div className="about-icon">🚀</div>
          <h2>Our Vision</h2>
          <p>
            To make career guidance more accessible and informative by
            providing students with personalized career suggestions and
            helping them understand different professional opportunities.
          </p>
        </div>
      </section>

      {/* How It Works */}
      <section className="how-section">
        <div className="section-heading">
          <span>OUR PROCESS</span>
          <h2>How It Works</h2>
          <div className="heading-line"></div>
          <p>Three simple steps to discover your career direction.</p>
        </div>

        <div className="steps-container">
          <div className="step-card">
            <div className="step-number">01</div>
            <div className="about-icon">📝</div>
            <h3>Enter Your Details</h3>
            <p>
              Provide your educational details, technical skills,
              interests and other relevant information.
            </p>
          </div>

          <div className="step-card">
  <div className="step-number">02</div>
  <div className="about-icon">🔍</div>
  <h3>Profile Analysis</h3>
  <p>
    Cognivance evaluates your skills, education, and interests to
    identify the career paths that fit you best.
  </p>
</div>

          <div className="step-card">
            <div className="step-number">03</div>
            <div className="about-icon">💡</div>
            <h3>Get Recommendations</h3>
            <p>
              Receive career suggestions with recommendation scores
              to help you explore suitable opportunities.
            </p>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="features-section">
        <div className="section-heading">
          <span>WHAT WE OFFER</span>
          <h2>Key Features</h2>
          <div className="heading-line"></div>
        </div>

        <div className="features-grid">
          <div className="feature-card">
            <span>🎯</span>
            <h3>Personalized Suggestions</h3>
            <p>Career recommendations based on individual student profiles.</p>
          </div>

          <div className="feature-card">
            <span>🧠</span>
            <h3>Machine Learning</h3>
            <p>Intelligent analysis of skills, interests and abilities.</p>
          </div>

          <div className="feature-card">
            <span>📊</span>
            <h3>Recommendation Scores</h3>
            <p>View scores to compare your recommended career options.</p>
          </div>

          <div className="feature-card">
            <span>💻</span>
            <h3>Easy to Use</h3>
            <p>A simple and user-friendly platform for students.</p>
          </div>
        </div>
      </section>

      {/* Technology */}
      <section className="technology-section">
        <div className="section-heading">
          <span>BUILT WITH</span>
          <h2>Technologies Used</h2>
          <div className="heading-line"></div>
        </div>

        <div className="technology-list">
          <span>React.js</span>
          <span>Python</span>
          <span>FastAPI</span>
          <span>Machine Learning</span>
          <span>MySQL</span>
        </div>
      </section>

      <footer className="about-footer">
        <h3 className="brand-title">
          Cogni<span className="brand-accent">vance</span>
        </h3>
        <p>Helping students make smarter career decisions.</p>
        <span>© 2026 Cognivance. All rights reserved.</span>
      </footer>
    </div>
  );
}

export default About;