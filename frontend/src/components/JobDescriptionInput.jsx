import React from 'react';

export default function JobDescriptionInput({ jdText, setJdText }) {
  const getWordCount = (text) => {
    if (!text.trim()) return 0;
    return text.trim().split(/\s+/).length;
  };

  const handleClear = () => {
    setJdText('');
  };

  return (
    <div className="glass-panel input-card">
      <h3 className="card-title">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
          <circle cx="8.5" cy="7" r="4"/>
          <polyline points="17 11 19 13 23 9"/>
        </svg>
        Job Description
      </h3>
      <p className="card-subtitle">Paste the full job description you are targeting</p>
      
      <textarea
        className="jd-textarea"
        placeholder="Paste requirements, skills, responsibilities, and qualifications here..."
        value={jdText}
        onChange={(e) => setJdText(e.target.value)}
      />
      
      <div className="jd-footer">
        <div className="word-count">
          {getWordCount(jdText)} words
        </div>
        {jdText && (
          <button className="clear-btn" onClick={handleClear}>
            Clear Text
          </button>
        )}
      </div>
    </div>
  );
}
