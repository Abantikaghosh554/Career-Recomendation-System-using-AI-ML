import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { careerDetails } from "../data/careerDetails";
import "./CareerDetails.css";

function CareerDetails() {
  const { careerName } = useParams();
  const navigate = useNavigate();

  const decodedName = decodeURIComponent(careerName || "");
  const matchedKey = Object.keys(careerDetails).find(
    (key) => key.toLowerCase() === decodedName.toLowerCase()
  );
  const career = matchedKey ? careerDetails[matchedKey] : null;

  const [theme, setTheme] = useState("dark");
  const [activeTab, setActiveTab] = useState("all");
  const [completedSteps, setCompletedSteps] = useState([]);
  const [copied, setCopied] = useState(false);

  // Load saved roadmap progress for this specific career
  useEffect(() => {
    if (!matchedKey) return;
    const saved = localStorage.getItem(`roadmap_progress_${matchedKey}`);
    setCompletedSteps(saved ? JSON.parse(saved) : []);
    setActiveTab("all");
  }, [matchedKey]);

  const toggleStep = (index) => {
    const updated = completedSteps.includes(index)
      ? completedSteps.filter((i) => i !== index)
      : [...completedSteps, index];

    setCompletedSteps(updated);
    localStorage.setItem(`roadmap_progress_${matchedKey}`, JSON.stringify(updated));
  };

  const handleCopyRoadmap = () => {
    if (!career) return;
    const text =
      `${matchedKey} Roadmap:\n` +
      career.futureRoadmap.map((s, i) => `${i + 1}. ${s}`).join("\n");
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (!career) {
    return (
      <div className={`cd-page cd-theme-${theme}`}>
        <div className="cd-bg-orb cd-orb-1"></div>
        <div className="cd-bg-orb cd-orb-2"></div>
        <header className="cd-navbar">
          <div className="cd-brand">
  <span className="brand-title">
    Cogni<span className="brand-accent">vance</span>
  </span>
</div>
          <nav className="cd-nav-links">
            <Link to="/">Home</Link>
            <Link to="/about">About</Link>
          </nav>
        </header>
        <main className="cd-container">
          <div className="cd-glass-card cd-not-found">
            <h1>Career Not Found</h1>
            <p>We could not find detailed resources for "{decodedName}".</p>
            <button className="cd-btn-primary" onClick={() => navigate("/")}>
              Back to Form
            </button>
          </div>
        </main>
      </div>
    );
  }

  const totalSteps = career.futureRoadmap.length;
  const progressPercent =
    totalSteps > 0 ? Math.round((completedSteps.length / totalSteps) * 100) : 0;

  return (
    <div className={`cd-page cd-theme-${theme}`}>
      {/* Ambient background glow orbs */}
      <div className="cd-bg-orb cd-orb-1"></div>
      <div className="cd-bg-orb cd-orb-2"></div>

      <header className="cd-navbar">
        <div
          className="cd-brand"
          onClick={() => navigate("/")}
          style={{ cursor: "pointer" }}
        >
          Cognivance Explorer
        </div>

        <nav className="cd-nav-links">
          <Link to="/">Home</Link>
          <Link to="/about">About</Link>
          <button
            className="cd-theme-toggle"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            title="Switch aesthetic theme"
          >
            {theme === "dark" ? "☀ Soft Aurora" : "☾ Midnight Glass"}
          </button>
        </nav>
      </header>

      <main className="cd-container">
        {/* Hero Card */}
        <section className="cd-glass-card cd-hero">
          <div className="cd-hero-top">
            <span className="cd-badge">Interactive Career Guide</span>
          </div>

          <h1>{matchedKey}</h1>
          <p className="cd-tagline">{career.tagline}</p>
          <p className="cd-overview">{career.overview}</p>

          {/* Interactive Filter Tabs */}
          <div className="cd-tabs">
            {[
              { id: "all", label: "All Resources" },
              { id: "learn", label: "Study & YouTube" },
              { id: "certs", label: "Certifications" },
              { id: "roadmap", label: "Interactive Roadmap" },
              { id: "tips", label: "Improvement Tips" }
            ].map((tab) => (
              <button
                key={tab.id}
                className={`cd-tab ${activeTab === tab.id ? "active" : ""}`}
                onClick={() => setActiveTab(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </section>

        {/* Main Content Grid */}
        <div className="cd-grid">
          {(activeTab === "all" || activeTab === "learn") && (
            <>
              <section className="cd-glass-card cd-panel">
                <div className="cd-panel-header">
                  <span className="cd-dot cd-dot-blue"></span>
                  <h2>Where to Study</h2>
                </div>
                <div className="cd-link-cards">
                  {career.whereToStudy.map((item, idx) => (
                    <a
                      key={idx}
                      href={item.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="cd-resource-card"
                    >
                      <span>{item.name}</span>
                      <span className="cd-arrow">↗</span>
                    </a>
                  ))}
                </div>
              </section>

              <section className="cd-glass-card cd-panel">
                <div className="cd-panel-header">
                  <span className="cd-dot cd-dot-rose"></span>
                  <h2>Best YouTube Resources</h2>
                </div>
                <div className="cd-link-cards">
                  {career.youtubeLinks.map((yt, idx) => (
                    <a
                      key={idx}
                      href={yt.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="cd-resource-card cd-yt-card"
                    >
                      <span>{yt.title}</span>
                      <span className="cd-play">▶</span>
                    </a>
                  ))}
                </div>
              </section>
            </>
          )}

          {(activeTab === "all" || activeTab === "certs") && (
            <section className="cd-glass-card cd-panel">
              <div className="cd-panel-header">
                <span className="cd-dot cd-dot-purple"></span>
                <h2>Recommended Certifications</h2>
              </div>
              <ul className="cd-styled-list">
                {career.certifications.map((cert, idx) => (
                  <li key={idx}>{cert}</li>
                ))}
              </ul>
            </section>
          )}

          {(activeTab === "all" || activeTab === "tips") && (
            <section className="cd-glass-card cd-panel">
              <div className="cd-panel-header">
                <span className="cd-dot cd-dot-emerald"></span>
                <h2>What to Improve</h2>
              </div>
              <ul className="cd-styled-list">
                {career.improvementTips.map((tip, idx) => (
                  <li key={idx}>{tip}</li>
                ))}
              </ul>
            </section>
          )}
        </div>

        {/* Interactive Roadmap Section */}
        {(activeTab === "all" || activeTab === "roadmap") && (
          <section className="cd-glass-card cd-roadmap-section">
            <div className="cd-roadmap-header">
              <div>
                <h2>Interactive Future Roadmap</h2>
                <p className="cd-roadmap-sub">
                  Click any milestone to track your progress
                </p>
              </div>
              <button className="cd-btn-ghost" onClick={handleCopyRoadmap}>
                {copied ? "✓ Copied!" : "Copy Roadmap"}
              </button>
            </div>

            <div className="cd-progress-wrapper">
              <div className="cd-progress-meta">
                <span>Your Progress</span>
                <strong>
                  {progressPercent}% ({completedSteps.length}/{totalSteps}{" "}
                  completed)
                </strong>
              </div>
              <div className="cd-progress-track">
                <div
                  className="cd-progress-fill"
                  style={{ width: `${progressPercent}%` }}
                ></div>
              </div>
            </div>

            <div className="cd-roadmap-steps">
              {career.futureRoadmap.map((step, idx) => {
                const isDone = completedSteps.includes(idx);
                return (
                  <div
                    key={idx}
                    className={`cd-step-card ${isDone ? "done" : ""}`}
                    onClick={() => toggleStep(idx)}
                  >
                    <div className="cd-checkbox">{isDone ? "✓" : idx + 1}</div>
                    <p>{step}</p>
                  </div>
                );
              })}
            </div>
          </section>
        )}

        {/* Bottom Navigation */}
       {/* Bottom Navigation */}
        <div className="cd-actions">
          <button className="cd-btn-secondary" onClick={() => navigate(-1)}>
            ← Back to Result
          </button>
          <button className="cd-btn-primary" onClick={() => navigate("/form")}>
            Try Another Assessment
          </button>
        </div>
      </main>
    </div>
  );
}

export default CareerDetails;