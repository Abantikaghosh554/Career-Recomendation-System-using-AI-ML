import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import API from "../services/api";
import "./CareerDetails.css";

function CareerDetails() {
  const { careerId } = useParams();
  const navigate = useNavigate();

  const [apiCareer, setApiCareer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState("");
  const [theme, setTheme] = useState("dark");
  const [activeTab, setActiveTab] = useState("all");
  const [completedSteps, setCompletedSteps] = useState([]);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    let cancelled = false;

    const fetchCareer = async () => {
      setLoading(true);
      setErrorMessage("");
      setApiCareer(null);

      try {
        const response = await API.get(`/careers/${careerId}`);
        if (!cancelled) {
          setApiCareer(response.data);
        }
      } catch (error) {
        if (!cancelled) {
          if (error.response?.status === 404 || error.response?.status === 422) {
            setErrorMessage(`We could not find a career with ID "${careerId}".`);
          } else {
            setErrorMessage("Could not load career details from the server. Please try again.");
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchCareer();
    return () => {
      cancelled = true;
    };
  }, [careerId]);

  const careerName = apiCareer?.name || "";
  const whereToStudy = apiCareer?.where_to_study || [];
  const youtubeLinks = apiCareer?.youtube_links || [];
  const certifications = apiCareer?.certifications || [];
  const futureRoadmap = apiCareer?.future_roadmap || [];
  const improvementTips = apiCareer?.improvement_tips || [];

  const hasRichGuide = Boolean(
    apiCareer &&
      (apiCareer.tagline ||
        apiCareer.overview ||
        futureRoadmap.length > 0 ||
        whereToStudy.length > 0)
  );

  useEffect(() => {
    if (!careerName) return;
    const saved = localStorage.getItem(`roadmap_progress_${careerName}`);
    setCompletedSteps(saved ? JSON.parse(saved) : []);
    setActiveTab("all");
  }, [careerName]);

  const toggleStep = (index) => {
    if (!careerName) return;
    const updated = completedSteps.includes(index)
      ? completedSteps.filter((i) => i !== index)
      : [...completedSteps, index];

    setCompletedSteps(updated);
    localStorage.setItem(`roadmap_progress_${careerName}`, JSON.stringify(updated));
  };

  const handleCopyRoadmap = () => {
    if (!hasRichGuide || futureRoadmap.length === 0) return;
    const text =
      `${careerName} Roadmap:\n` +
      futureRoadmap.map((s, i) => `${i + 1}. ${s}`).join("\n");
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className={`cd-page cd-theme-${theme}`}>
        <div className="cd-bg-orb cd-orb-1"></div>
        <div className="cd-bg-orb cd-orb-2"></div>
        <main className="cd-container">
          <div className="cd-glass-card cd-not-found">
            <h1>Loading Career Guide...</h1>
            <p>Fetching career details from the server.</p>
          </div>
        </main>
      </div>
    );
  }

  if (!apiCareer) {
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
            <p>{errorMessage}</p>
            <button className="cd-btn-primary" onClick={() => navigate("/form")}>
              Back to Form
            </button>
          </div>
        </main>
      </div>
    );
  }

  if (!hasRichGuide) {
    const dbSkills = apiCareer.required_skills
      ? apiCareer.required_skills.split(",").map((s) => s.trim()).filter(Boolean)
      : [];

    return (
      <div className={`cd-page cd-theme-${theme}`}>
        <div className="cd-bg-orb cd-orb-1"></div>
        <div className="cd-bg-orb cd-orb-2"></div>
        <header className="cd-navbar">
          <div className="cd-brand" onClick={() => navigate("/")} style={{ cursor: "pointer" }}>
            Cognivance Explorer
          </div>
          <nav className="cd-nav-links">
            <Link to="/">Home</Link>
            <Link to="/about">About</Link>
          </nav>
        </header>
        <main className="cd-container">
          <section className="cd-glass-card cd-hero">
            <span className="cd-badge">Career Overview</span>
            <h1>{apiCareer.name}</h1>
            <p className="cd-overview">{apiCareer.description}</p>
            {dbSkills.length > 0 && (
              <ul className="cd-styled-list">
                {dbSkills.map((skill) => (
                  <li key={skill}>{skill}</li>
                ))}
              </ul>
            )}
          </section>
          <div className="cd-actions">
            <button className="cd-btn-secondary" onClick={() => navigate(-1)}>
              {"\u2190 Back to Result"}
            </button>
            <button className="cd-btn-primary" onClick={() => navigate("/form")}>
              Try Another Assessment
            </button>
          </div>
        </main>
      </div>
    );
  }

  const totalSteps = futureRoadmap.length;
  const progressPercent =
    totalSteps > 0 ? Math.round((completedSteps.length / totalSteps) * 100) : 0;

  return (
    <div className={`cd-page cd-theme-${theme}`}>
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
            {theme === "dark" ? "\u2600 Soft Aurora" : "\u263E Midnight Glass"}
          </button>
        </nav>
      </header>

      <main className="cd-container">
        <section className="cd-glass-card cd-hero">
          <div className="cd-hero-top">
            <span className="cd-badge">Interactive Career Guide</span>
          </div>

          <h1>{careerName}</h1>
          {apiCareer.tagline && <p className="cd-tagline">{apiCareer.tagline}</p>}
          <p className="cd-overview">{apiCareer.overview || apiCareer.description}</p>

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

        <div className="cd-grid">
          {(activeTab === "all" || activeTab === "learn") && (
            <>
              <section className="cd-glass-card cd-panel">
                <div className="cd-panel-header">
                  <span className="cd-dot cd-dot-blue"></span>
                  <h2>Where to Study</h2>
                </div>
                <div className="cd-link-cards">
                  {whereToStudy.map((item, idx) => (
                    <a
                      key={idx}
                      href={item.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="cd-resource-card"
                    >
                      <span>{item.name}</span>
                      <span className="cd-arrow">{"\u2197"}</span>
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
                  {youtubeLinks.map((yt, idx) => (
                    <a
                      key={idx}
                      href={yt.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="cd-resource-card cd-yt-card"
                    >
                      <span>{yt.title}</span>
                      <span className="cd-play">{"\u25B6"}</span>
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
                {certifications.map((cert, idx) => (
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
                {improvementTips.map((tip, idx) => (
                  <li key={idx}>{tip}</li>
                ))}
              </ul>
            </section>
          )}
        </div>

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
                {copied ? "\u2713 Copied!" : "Copy Roadmap"}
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
              {futureRoadmap.map((step, idx) => {
                const isDone = completedSteps.includes(idx);
                return (
                  <div
                    key={idx}
                    className={`cd-step-card ${isDone ? "done" : ""}`}
                    onClick={() => toggleStep(idx)}
                  >
                    <div className="cd-checkbox">{isDone ? "\u2713" : idx + 1}</div>
                    <p>{step}</p>
                  </div>
                );
              })}
            </div>
          </section>
        )}

        <div className="cd-actions">
          <button className="cd-btn-secondary" onClick={() => navigate(-1)}>
            {"\u2190 Back to Result"}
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
