import React, { useState } from 'react';

export default function Dashboard({ results, onReset }) {
  const [activeTab, setActiveTab] = useState('suggestions');
  const [expandedQuestionIdx, setExpandedQuestionIdx] = useState(null);
  const [copied, setCopied] = useState(false);

  const {
    overall_score: legacyOverallScore = 0,
    ats_score,
    match_percentage,
    skills_score: legacySkillsScore = 0,
    keyword_score: legacyKeywordScore = 0,
    experience_score: legacyExperienceScore = 0,
    education_score: legacyEducationScore = 0,
    candidate = '',
    target_job = '',
    matched_skills = [],
    missing_skills = [],
    missing_keywords = [],
    strengths: suppliedStrengths = [],
    weaknesses: suppliedWeaknesses = [],
    detected_experience = { required: 0, candidate: 0 },
    detected_education = { required: 0, candidate: 0 },
    score_explanation = '',
    suggestions: legacySuggestions = [],
    resume_suggestions = [],
    resume_rewrite_suggestions = [],
    cover_letter = '',
    interview_questions: rawInterviewQuestions = [],
    mock_data_used = false
  } = results;

  const overall_score = ats_score ?? legacyOverallScore;
  const display_match_percentage = match_percentage ?? overall_score;
  const skills_score = legacySkillsScore || ats_score || 0;
  const keyword_score = legacyKeywordScore || ats_score || 0;
  const experience_score = legacyExperienceScore || ats_score || 0;
  const education_score = legacyEducationScore || ats_score || 0;
  const suggestions = resume_suggestions.length ? resume_suggestions : legacySuggestions;
  const interview_questions = Array.isArray(rawInterviewQuestions)
    ? rawInterviewQuestions
    : [
        ...(rawInterviewQuestions.hr || []).map((item) => ({ ...item, category: 'HR Questions' })),
        ...(rawInterviewQuestions.technical || []).map((item) => ({ ...item, category: 'Technical Questions' })),
        ...(rawInterviewQuestions.resume || []).map((item) => ({ ...item, category: 'Resume-Based Questions' })),
      ];

  // SVG Circular progress math
  const radius = 80;
  const circumference = 2 * Math.PI * radius; // ~502.65
  const strokeDashoffset = circumference - (overall_score / 100) * circumference;

  const getScoreColor = (score) => {
    if (score < 50) return 'var(--danger)';
    if (score < 75) return 'var(--warning)';
    return 'var(--success)';
  };

  const handleCopy = () => {
    if (!cover_letter) return;
    navigator.clipboard.writeText(cover_letter);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const toggleQuestion = (idx) => {
    setExpandedQuestionIdx(expandedQuestionIdx === idx ? null : idx);
  };

  const formatEduLevel = (level) => {
    if (level === 3) return 'PhD';
    if (level === 2) return "Master's Degree";
    if (level === 1) return "Bachelor's Degree";
    return 'Not Specified';
  };

  const parseSuggestion = (description = '') => {
    const values = {};
    description.split('\n').forEach((line) => {
      const match = line.match(/^(Current|Suggested|Why):\s*(.*)$/i);
      if (match) values[match[1].toLowerCase()] = match[2];
    });
    return values;
  };

  const rewrite_suggestions = resume_rewrite_suggestions.length
    ? resume_rewrite_suggestions
    : legacySuggestions.map((item) => {
        const parsed = parseSuggestion(item.description);
        return parsed.current ? {
          title: item.category || 'Resume rewrite',
          current_text: parsed.current,
          suggested_text: parsed.suggested || '',
          why: parsed.why || '',
        } : null;
      }).filter(Boolean);

  const strengths = suppliedStrengths.length ? suppliedStrengths : [
    matched_skills.length > 0 && `${matched_skills.length} job skill${matched_skills.length === 1 ? '' : 's'} found in your resume`,
    experience_score >= 75 && 'Experience level aligns well with the role',
    education_score >= 75 && 'Education requirement is met or exceeded',
    keyword_score >= 75 && 'Strong keyword alignment with the job description',
  ].filter(Boolean);

  const weaknesses = suppliedWeaknesses.length ? suppliedWeaknesses : [
    missing_skills.length > 0 && `${missing_skills.length} requested skill${missing_skills.length === 1 ? '' : 's'} not detected`,
    experience_score < 75 && 'Experience evidence is below the role requirement',
    education_score < 75 && 'Education requirement may need clearer evidence',
    keyword_score < 75 && 'Important job-description keywords need stronger coverage',
  ].filter(Boolean);

  return (
    <div className="dashboard-container">
      {/* Alert banner if mock data was used */}
      {mock_data_used && (
        <div className="alert-banner">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
          <span>Demo Mode: GEMINI_API_KEY is not configured on the backend. Showing analysis based on parser calculations and simulated AI recommendations.</span>
        </div>
      )}

      {/* Dashboard Top Header */}
      <div className="dash-header">
        <div>
          <span className="eyebrow">Analysis results</span>
          <h2>{candidate || 'Your resume match report'}</h2>
          <p className="dashboard-subtitle">{target_job || 'A focused view of your ATS match, gaps, and next steps.'}</p>
        </div>
        <button className="new-analysis-btn" onClick={onReset}>
          Analyze New Resume
        </button>
      </div>

      {/* Main Stats Grid */}
      <div className="dash-grid-top">
        {/* Score Card */}
        <div className="glass-panel score-card">
          <span className="eyebrow">Overall ATS Score</span>
          <div className="circle-chart-container">
            <svg className="circle-svg" viewBox="0 0 180 180">
              <circle className="circle-bg" cx="90" cy="90" r={radius} />
              <circle 
                className="circle-progress" 
                cx="90" 
                cy="90" 
                r={radius} 
                stroke={getScoreColor(overall_score)}
                style={{
                  strokeDashoffset,
                  filter: `drop-shadow(0 0 8px ${getScoreColor(overall_score)})`
                }}
              />
            </svg>
            <div className="circle-text">
              <span className="score-number" style={{ color: getScoreColor(overall_score) }}>{display_match_percentage}%</span>
              <span className="score-label">Match Percentage</span>
            </div>
          </div>

          <div className="score-breakdown-list">
            {/* Skills Score */}
            <div className="breakdown-item">
              <div className="breakdown-info">
                <span className="breakdown-label">Skills Match</span>
                <span className="breakdown-val">{skills_score}%</span>
              </div>
              <div className="progress-bar-bg">
                <div 
                  className="progress-bar-fill" 
                  style={{ width: `${skills_score}%`, backgroundColor: getScoreColor(skills_score) }}
                ></div>
              </div>
            </div>

            {/* Keyword Score */}
            <div className="breakdown-item">
              <div className="breakdown-info">
                <span className="breakdown-label">Keyword Match</span>
                <span className="breakdown-val">{keyword_score}%</span>
              </div>
              <div className="progress-bar-bg">
                <div 
                  className="progress-bar-fill" 
                  style={{ width: `${keyword_score}%`, backgroundColor: getScoreColor(keyword_score) }}
                ></div>
              </div>
            </div>

            {/* Experience Score */}
            <div className="breakdown-item">
              <div className="breakdown-info">
                <span className="breakdown-label">Experience Match</span>
                <span className="breakdown-val">{experience_score}%</span>
              </div>
              <div className="progress-bar-bg">
                <div 
                  className="progress-bar-fill" 
                  style={{ width: `${experience_score}%`, backgroundColor: getScoreColor(experience_score) }}
                ></div>
              </div>
            </div>

            {/* Education Score */}
            <div className="breakdown-item">
              <div className="breakdown-info">
                <span className="breakdown-label">Education Match</span>
                <span className="breakdown-val">{education_score}%</span>
              </div>
              <div className="progress-bar-bg">
                <div 
                  className="progress-bar-fill" 
                  style={{ width: `${education_score}%`, backgroundColor: getScoreColor(education_score) }}
                ></div>
              </div>
            </div>
          </div>
        </div>

        {/* AI Score Explanation & Metrics */}
        <div className="glass-panel summary-card">
          <div>
            <span className="eyebrow">ATS Explanation</span>
            <h3 className="summary-heading">How your resume compares</h3>
            <p className="summary-text score-explanation-text">{score_explanation}</p>
            <div className="score-weight-chips" aria-label="ATS score weights">
              <span>Skills <strong>40%</strong></span>
              <span>Keywords <strong>30%</strong></span>
              <span>Experience <strong>20%</strong></span>
              <span>Education <strong>10%</strong></span>
            </div>
          </div>

          <div className="summary-metrics">
            <div className="metric-box">
              <span className="metric-lbl">Years of Experience</span>
              <span className="metric-val">
                {detected_experience.candidate} yrs / {detected_experience.required} yrs (Req.)
              </span>
            </div>
            <div className="metric-box">
              <span className="metric-lbl">Education Level</span>
              <span className="metric-val">
                {formatEduLevel(detected_education.candidate)} / {formatEduLevel(detected_education.required)} (Req.)
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Skills Match vs Missing Tags */}
      <div className="glass-panel skills-comparison-card">
        <h3 className="card-title" style={{ marginBottom: '1.5rem' }}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="12 2 22 8.5 22 15.5 12 22 2 15.5 2 8.5 12 2"/>
            <line x1="12" y1="22" x2="12" y2="15.5"/>
            <polyline points="22 8.5 12 15.5 2 8.5"/>
            <polyline points="2 15.5 12 8.5 22 15.5"/>
            <line x1="12" y1="2" x2="12" y2="8.5"/>
          </svg>
          Skills Match
        </h3>
        <div className="skills-split-grid">
          {/* Matched Skills */}
          <div className="skills-column">
            <h4 className="skills-column-title matched">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              Matched Skills ({matched_skills.length})
            </h4>
            {matched_skills.length > 0 ? (
              <div className="tags-wrap">
                {matched_skills.map((skill, index) => (
                  <span key={index} className="skill-tag matched">{skill}</span>
                ))}
              </div>
            ) : (
              <p className="empty-tags-hint">No matched skills detected.</p>
            )}
          </div>

          {/* Missing Skills */}
          <div className="skills-column">
            <h4 className="skills-column-title missing">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10"/>
                <line x1="12" y1="8" x2="12" y2="12"/>
                <line x1="12" y1="16" x2="12.01" y2="16"/>
              </svg>
              Missing Skills ({missing_skills.length})
            </h4>
            {missing_skills.length > 0 ? (
              <div className="tags-wrap">
                {missing_skills.map((skill, index) => (
                  <span key={index} className="skill-tag missing">{skill}</span>
                ))}
              </div>
            ) : (
              <p className="empty-tags-hint">No missing keywords! Your profile is extremely well-optimized.</p>
            )}
          </div>
        </div>
      </div>

      <div className="insights-grid">
        <section className="glass-panel insight-card strength-card">
          <div className="insight-heading">
            <span className="insight-icon">✓</span>
            <h3>Strengths</h3>
          </div>
          {strengths.length ? (
            <ul className="insight-list">
              {strengths.map((strength) => <li key={strength}>{strength}</li>)}
            </ul>
          ) : <p className="empty-tags-hint">Add more role-relevant evidence to highlight strengths.</p>}
        </section>

        <section className="glass-panel insight-card weakness-card">
          <div className="insight-heading">
            <span className="insight-icon">!</span>
            <h3>Weaknesses</h3>
          </div>
          {weaknesses.length ? (
            <ul className="insight-list">
              {weaknesses.map((weakness) => <li key={weakness}>{weakness}</li>)}
            </ul>
          ) : <p className="empty-tags-hint">No material gaps were detected in the available data.</p>}
        </section>

        <section className="glass-panel insight-card keywords-card">
          <div className="insight-heading">
            <span className="insight-icon">#</span>
            <h3>Missing Keywords</h3>
          </div>
          {(missing_keywords.length ? missing_keywords : missing_skills).length ? (
            <div className="tags-wrap">
              {(missing_keywords.length ? missing_keywords : missing_skills).slice(0, 6).map((keyword) => (
                <span key={keyword} className="skill-tag missing">{keyword}</span>
              ))}
            </div>
          ) : <p className="empty-tags-hint">No important missing keywords detected.</p>}
        </section>
      </div>

      {/* Tabs navigation */}
      <div className="tabs-section">
        <nav className="tab-nav">
          <button 
            className={`tab-btn ${activeTab === 'suggestions' ? 'active' : ''}`}
            onClick={() => setActiveTab('suggestions')}
          >
            Resume Improvement Plan
          </button>
          <button 
            className={`tab-btn ${activeTab === 'coverletter' ? 'active' : ''}`}
            onClick={() => setActiveTab('coverletter')}
          >
            Cover Letter
          </button>
          <button
            className={`tab-btn ${activeTab === 'rewrites' ? 'active' : ''}`}
            onClick={() => setActiveTab('rewrites')}
          >
            Resume Rewrite Suggestions
          </button>
          <button 
            className={`tab-btn ${activeTab === 'interview' ? 'active' : ''}`}
            onClick={() => setActiveTab('interview')}
          >
            Interview Questions
          </button>
        </nav>

        {/* Tab Contents */}
        <div className="tab-content">
          {/* Suggestions Tab */}
          {activeTab === 'suggestions' && (
            <div className="suggestions-grid">
              <div className="plan-intro">
                <div>
                  <span className="eyebrow">Career improvement plan</span>
                  <h3>Prioritize the changes that improve your next application.</h3>
                </div>
                <p>Suggestions are evidence-based. Add a missing skill only after you can support it with real experience.</p>
              </div>
              {suggestions.length > 0 ? (
                suggestions.map((item, idx) => {
                  // Determine helper styling based on category indices
                  const categories = ["Professional Summary", "Measurable Achievements", "Missing Technologies", "Project Descriptions", "Keyword Optimization"];
                  const classIdx = (categories.indexOf(item.category) % 5) + 1;
                  const rewrite = parseSuggestion(item.description);
                  const isStructuredSuggestion = Boolean(item.title || item.suggested_text);
                  
                  return (
                    <div key={idx} className={`glass-panel suggestion-item-card category-${classIdx}`}>
                      <div className="suggestion-header">
                        <span className={`suggestion-cat-badge priority-${(item.priority || 'medium').toLowerCase()}`}>Priority: {item.priority || item.category}</span>
                        {isStructuredSuggestion && <strong className="suggestion-title">{item.title}</strong>}
                      </div>
                      {isStructuredSuggestion ? (
                        <div className="suggestion-rewrite">
                          <p className="rewrite-why"><strong>Why it matters:</strong> {item.reason}</p>
                          <div className="rewrite-block suggested"><span>Suggested text</span><p>{item.suggested_text}</p></div>
                        </div>
                      ) : rewrite.current || rewrite.suggested || rewrite.why ? (
                        <div className="suggestion-rewrite">
                          {rewrite.current && <div className="rewrite-block current"><span>Current</span><p>{rewrite.current}</p></div>}
                          {rewrite.suggested && <div className="rewrite-block suggested"><span>Suggested</span><p>{rewrite.suggested}</p></div>}
                          {rewrite.why && <p className="rewrite-why"><strong>Why it helps:</strong> {rewrite.why}</p>}
                        </div>
                      ) : <p className="suggestion-desc">{item.description}</p>}
                    </div>
                  );
                })
              ) : (
                <div className="glass-panel suggestion-item-card">
                  <p className="suggestion-desc">No suggestions needed. Your resume matches perfectly!</p>
                </div>
              )}
            </div>
          )}

          {/* Cover Letter Tab */}
          {activeTab === 'coverletter' && (
            <div className="glass-panel cover-letter-card">
              <div className="cover-letter-header">
                <span className="cl-title">Personalized Cover Letter</span>
                <button className={`copy-btn ${copied ? 'copied' : ''}`} onClick={handleCopy}>
                  {copied ? (
                    <>
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="20 6 9 17 4 12"/>
                      </svg>
                      Copied!
                    </>
                  ) : (
                    <>
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                      </svg>
                      Copy Letter
                    </>
                  )}
                </button>
              </div>
              <div className="cover-letter-body">{cover_letter}</div>
            </div>
          )}

          {activeTab === 'rewrites' && (
            <div className="rewrite-suggestions-grid">
              {rewrite_suggestions.length ? rewrite_suggestions.map((item, idx) => (
                <article className="glass-panel rewrite-suggestion-card" key={`${item.title}-${idx}`}>
                  <div className="suggestion-header">
                    <span className="suggestion-cat-badge">{item.title}</span>
                  </div>
                  <div className="rewrite-block current"><span>Current</span><p>{item.current_text}</p></div>
                  <div className="rewrite-arrow" aria-hidden="true">→</div>
                  <div className="rewrite-block suggested"><span>Suggested</span><p>{item.suggested_text}</p></div>
                  {item.why && <p className="rewrite-why"><strong>Why it helps:</strong> {item.why}</p>}
                </article>
              )) : <div className="glass-panel suggestion-item-card"><p className="suggestion-desc">No safe rewrites were generated. Add more detail to the resume to receive concrete, evidence-based rewrites.</p></div>}
            </div>
          )}

          {/* Interview Prep Tab */}
          {activeTab === 'interview' && (
            <div className="interview-split">
              {interview_questions.length > 0 ? (
                interview_questions.map((item, idx) => {
                  const isOpen = expandedQuestionIdx === idx;
                  return (
                    <div key={idx} className={`question-card ${isOpen ? 'open' : ''}`}>
                      <div className="question-head" onClick={() => toggleQuestion(idx)}>
                        <div className="question-left">
                          <span className="question-cat-tag">{item.category}</span>
                          <span className="question-text">{item.question}</span>
                        </div>
                        <div className="arrow-icon">
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                            <polyline points="6 9 12 15 18 9"/>
                          </svg>
                        </div>
                      </div>
                      <div className="question-body">
                        <div className="answer-container">
                          <div className="answer-label">Suggested Strategy & Answer</div>
                          <p className="answer-text">{item.suggested_answer}</p>
                        </div>
                      </div>
                    </div>
                  );
                })
              ) : (
                <p className="empty-tags-hint">No questions generated.</p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
