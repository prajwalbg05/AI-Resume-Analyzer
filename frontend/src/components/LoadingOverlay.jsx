import React, { useState, useEffect } from 'react';

const LOADING_STEPS = [
  "Uploading your resume PDF...",
  "Extracting text content...",
  "Parsing profile information...",
  "Matching candidate skills to job description...",
  "Running rule-based ATS scoring engine...",
  "Consulting Google Gemini AI model...",
  "Generating personalized improvements...",
  "Drafting tailored cover letter...",
  "Assembling customized interview prep questions...",
  "Finalizing dashboard view..."
];

export default function LoadingOverlay() {
  const [currentStepIdx, setCurrentStepIdx] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStepIdx((prevIdx) => {
        if (prevIdx < LOADING_STEPS.length - 1) {
          return prevIdx + 1;
        }
        return prevIdx;
      });
    }, 1800); // Progress the message every 1.8 seconds

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="loading-overlay">
      <div className="loader-container">
        <div className="loader-ring">
          <div className="loader-ring-outer"></div>
          <div className="loader-ring-inner"></div>
          <div className="loader-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>
            </svg>
          </div>
        </div>
        <h2 className="loading-title">Analyzing Profile</h2>
        <div className="loading-step">{LOADING_STEPS[currentStepIdx]}</div>
      </div>
    </div>
  );
}
