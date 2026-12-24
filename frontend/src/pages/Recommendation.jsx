import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../services/api";
import "./Recommendation.css";

function Recommendation() {
  const navigate = useNavigate();

  const [recommendation, setRecommendation] = useState(null);
  const [mlResult, setMlResult] = useState(null);
  const [careers, setCareers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const storedResult = sessionStorage.getItem("recommendationResult");

    if (!storedResult) {
      navigate("/");
      return;
    }

    const result = JSON.parse(storedResult);
    if (result.career_id == null || !result.raw_scores || !result.max_scores) {
      navigate("/form");
      return;
    }
    setRecommendation(result);

    const storedMl = sessionStorage.getItem("mlRecommendationResult");
    if (storedMl) {
      try {
        setMlResult(JSON.parse(storedMl));
      } catch {
        setMlResult(null);
      }
    } else {
      setMlResult(null);
    }

    const fetchCareers = async () => {
      try {
        const response = await API.get("/careers");
        setCareers(response.data);
      } catch (error) {
        console.error("Failed to load career data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchCareers();
  }, [navigate]);

  if (!recommendation || loading) {
    return (
      <div className="recommendation-loading">
        <div className="loading-card">
          <div className="loading-spinner"></div>
          <h2>Preparing Your Career Result</h2>
          <p>Please wait while we load your recommendation.</p>
        </div>
      </div>
    );
  }

  const recommendedCareer = recommendation.recommended_career;
  const careerScores = recommendation.career_scores || {};
  const rawScores = recommendation.raw_scores || {};
  const maxScores = recommendation.max_scores || {};
  const tiedCareers = recommendation.tied_careers || [];
  const otherTiedCareers = tiedCareers.filter(
    (name) => name !== recommendedCareer
  );

  const careerDetails = careers.find(
    (career) => career.id === recommendation.career_id
  );

  const scoreEntries = Object.entries(careerScores)
    .sort(([nameA, scoreA], [nameB, scoreB]) => {
      const diff = Number(scoreB) - Number(scoreA);
      if (diff !== 0) return diff;
      const rawDiff =
        Number(rawScores[nameB] || 0) - Number(rawScores[nameA] || 0);
      if (rawDiff !== 0) return rawDiff;
      return nameA.localeCompare(nameB);
    })
    .slice(0, 4);

  const requiredSkills = careerDetails?.required_skills
    ? careerDetails.required_skills
        .split(",")
        .map((skill) => skill.trim())
        .filter(Boolean)
    : [];

  const description =
    careerDetails?.description ||
    "This career recommendation is based on your submitted education, skills, interests, and profile information.";

  const handleBackToForm = () => {
    navigate("/form");
  };

  const handleExploreCareer = () => {
    if (recommendation.career_id != null) {
      navigate(`/career/${recommendation.career_id}`);
    } else {
      navigate("/");
    }
  };

  return (
    <div className="recommendation-page">
      <nav className="recommendation-navbar">
        <div className="brand-section">
          <div className="brand-icon">🎓</div>
          <span className="brand-title">
  Cogni<span className="brand-accent">vance</span>
</span>
        </div>

        <div className="nav-links">
          <button className="nav-link active" onClick={() => navigate("/")}>
            Home
          </button>
          <button className="nav-link" onClick={() => navigate("/about")}>
            About
          </button>
        </div>
      </nav>

      <main className="recommendation-container">
        <section className="result-header">
          <span className="result-label">YOUR CAREER RESULT</span>

          <h1>
            Your Career <span>Result</span>
          </h1>

          <p>
            Based on your education, skills, interests, and profile,
            we identified a career path that matches your current profile.
          </p>
        </section>

        <section className="recommended-card">
          <div className="recommended-career-icon">
            <svg viewBox="0 0 64 64" aria-hidden="true">
              <rect x="10" y="38" width="10" height="16" rx="2"></rect>
              <rect x="27" y="28" width="10" height="26" rx="2"></rect>
              <rect x="44" y="16" width="10" height="38" rx="2"></rect>
            </svg>
          </div>

          <div className="recommended-content">
            <div className="recommendation-badge">
              ✦ Recommended Career
            </div>

            <h2>{recommendedCareer}</h2>

            <p>{description}</p>
          </div>

          <div className="career-illustration">
            <img
              src="/images/career-analytics-illustration.png"
              alt="Career analytics illustration"
            />
          </div>
        </section>

        <section className="why-career-card">
          <div className="why-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24">
              <path d="M9 18h6" />
              <path d="M10 21h4" />
              <path d="M8.5 14.5C7.55 13.65 7 12.42 7 11a5 5 0 0 1 10 0c0 1.42-.55 2.65-1.5 3.5-.7.63-1.1 1.18-1.25 2H9.75c-.15-.82-.55-1.37-1.25-2Z" />
              <path d="M12 2v1" />
              <path d="M4.93 4.93l.7.7" />
              <path d="M19.07 4.93l-.7.7" />
            </svg>
          </div>

          <div>
            <h3>Why this career?</h3>
            <p>
              This career received the highest normalized skill match from the
              recommendation engine based on your submitted profile.
              {recommendation.is_tie && otherTiedCareers.length > 0 && (
                <>
                  {" "}
                  Tied on match percentage with {otherTiedCareers.join(", ")}{" "}
                  (ordered by total rated points, then alphabetically).
                </>
              )}
            </p>

            <div className="skill-chips">
              {requiredSkills.length > 0 ? (
                requiredSkills.map((skill) => (
                  <span className="skill-chip" key={skill}>
                    {skill}
                  </span>
                ))
              ) : (
                <span className="skill-chip">
                  Career skills available in Career Explorer
                </span>
              )}
            </div>
          </div>
        </section>

        <section className="scores-section">
          <div className="section-heading">
            <div className="score-title-group">
              <div className="score-title-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24">
                  <rect x="3" y="13" width="4" height="8" rx="1" />
                  <rect x="10" y="9" width="4" height="12" rx="1" />
                  <rect x="17" y="4" width="4" height="17" rx="1" />
                </svg>
              </div>

              <div>
                <h2>Career Match Scores</h2>
                <p>Top career options based on your profile:</p>
              </div>
            </div>

            <span className="score-note">
              Based on your profile
            </span>
          </div>

          <div className="scores-card">
            {scoreEntries.map(([career, score]) => {
              const percentage = Math.min(Math.max(Number(score), 0), 100);
              const rawScore = rawScores[career];
              const maxScore = maxScores[career];

              return (
                <div className="score-row" key={career}>
                  <div className="score-info">
                    <span className="career-name">{career}</span>
                    <strong>
                      {rawScore != null && maxScore != null
                        ? `${rawScore}/${maxScore}`
                        : `${percentage.toFixed(1)}%`}
                    </strong>
                  </div>

                  <div className="score-bar">
                    <div
                      className={`score-fill ${
                        career === recommendedCareer ? "highlight" : ""
                      }`}
                      style={{ width: `${percentage}%` }}
                    ></div>
                  </div>

                  <span className="score-percentage">
                    {Number.isInteger(percentage)
                      ? `${percentage}%`
                      : `${percentage.toFixed(1)}%`}
                  </span>
                </div>
              );
            })}
          </div>
        </section>

        {mlResult && (
          <section className="ml-comparison-section">
            <div className="ml-header">
              <div>
                <span className="ml-badge">
                  ML Comparison &middot; {mlResult.model_name} v{mlResult.model_version}
                </span>
                <h2>Machine Learning Prediction</h2>
              </div>
              <span
                className={`ml-agreement-pill ${
                  mlResult.predicted_career === recommendedCareer ? "agree" : "differ"
                }`}
              >
                {mlResult.predicted_career === recommendedCareer
                  ? "Agrees with Rule Engine"
                  : "Differs from Rule Engine"}
              </span>
            </div>

            <div className="ml-body">
              <div className="ml-summary-box">
                <span className="ml-summary-label">Top ML Prediction</span>
                <h3>{mlResult.predicted_career}</h3>
                <p className="ml-confidence">
                  Estimated probability: <strong>{Number(mlResult.confidence).toFixed(1)}%</strong>
                </p>
                {mlResult.career_id != null &&
                  mlResult.predicted_career !== recommendedCareer && (
                    <button
                      type="button"
                      className="ml-explore-btn"
                      onClick={() => navigate(`/career/${mlResult.career_id}`)}
                    >
                      Explore {mlResult.predicted_career}
                    </button>
                  )}
              </div>

              <div className="ml-probs-box">
                {(mlResult.top_predictions || []).map((item) => {
                  const pct = Math.min(Math.max(Number(item.probability), 0), 100);
                  return (
                    <div className="ml-prob-row" key={item.name}>
                      <span className="ml-prob-name">{item.name}</span>
                      <div className="ml-prob-bar">
                        <div
                          className={`ml-prob-fill ${
                            item.name === mlResult.predicted_career ? "top" : ""
                          }`}
                          style={{ width: `${pct}%` }}
                        ></div>
                      </div>
                      <span className="ml-prob-pct">{pct.toFixed(1)}%</span>
                    </div>
                  );
                })}
              </div>
            </div>

            {mlResult.data_note && (
              <p className="ml-data-note">{mlResult.data_note}</p>
            )}
          </section>
        )}

        <section className="overview-section">
          <div className="section-heading">
            <div>
              <span className="section-label">CAREER INFORMATION</span>
              <h2>Career Overview</h2>
            </div>
          </div>

          <div className="overview-grid">
            <div className="overview-card">
              <div className="overview-icon">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <circle cx="12" cy="12" r="8"></circle>
                  <circle cx="12" cy="12" r="3"></circle>
                  <path d="M12 4V2"></path>
                  <path d="M20 12h2"></path>
                </svg>
              </div>
              <h3>Key Responsibilities</h3>
              <p>{description}</p>
            </div>

            <div className="overview-card">
              <div className="overview-icon">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <rect x="4" y="12" width="4" height="8" rx="1"></rect>
                  <rect x="10" y="8" width="4" height="12" rx="1"></rect>
                  <rect x="16" y="4" width="4" height="16" rx="1"></rect>
                </svg>
              </div>
              <h3>Required Skills</h3>

              {requiredSkills.length > 0 ? (
                <ul>
                  {requiredSkills.map((skill) => (
                    <li key={skill}>{skill}</li>
                  ))}
                </ul>
              ) : (
                <p>Skill information is available in Career Explorer.</p>
              )}
            </div>

            <div className="overview-card">
              <div className="overview-icon">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <circle cx="8" cy="8" r="3"></circle>
                  <circle cx="16" cy="8" r="3"></circle>
                  <path d="M3 20c0-3 2-5 5-5s5 2 5 5"></path>
                  <path d="M11 20c0-3 2-5 5-5s5 2 5 5"></path>
                </svg>
              </div>
              <h3>Career Opportunities</h3>
              <p>
                Explore detailed career information and available
                opportunities through the Career Explorer.
              </p>
            </div>

            <div className="overview-card">
              <div className="overview-icon">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M4 19V5"></path>
                  <path d="M4 19h16"></path>
                  <path d="M7 15l4-4 3 2 5-6"></path>
                  <path d="M15 7h4v4"></path>
                </svg>
              </div>
              <h3>Average Salary</h3>
              <p>
                Salary information is not provided by the current
                career recommendation API.
              </p>
            </div>
          </div>
        </section>

        <div className="bottom-actions">
          <button
            className="secondary-button"
            onClick={handleBackToForm}
          >
            ← Back to Form
          </button>

          <button
            className="primary-button"
            onClick={handleExploreCareer}
          >
            Explore Career Details
            <span>→</span>
          </button>
        </div>
      </main>
    </div>
  );
}

export default Recommendation;