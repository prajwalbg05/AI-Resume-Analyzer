import React, { useState } from 'react';
import Header from './components/Header';
import UploadZone from './components/UploadZone';
import JobDescriptionInput from './components/JobDescriptionInput';
import LoadingOverlay from './components/LoadingOverlay';
import Dashboard from './components/Dashboard';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const FIGMA_SAMPLE_RESULTS = {
  candidate: 'Alex Mercer, Senior Frontend Engineer',
  target_job: 'Staff React Developer at FinTech Corp',
  overall_score: 78,
  skills_score: 80,
  keyword_score: 72,
  experience_score: 85,
  education_score: 75,
  matched_skills: ['React', 'TypeScript', 'JavaScript', 'Component Architecture'],
  missing_skills: ['Docker', 'GraphQL', 'Micro-frontends', 'Jest', 'TailwindCSS'],
  matched_keywords: ['react', 'typescript', 'frontend', 'architecture'],
  missing_keywords: ['docker', 'graphql', 'micro-frontends', 'jest', 'tailwindcss'],
  detected_experience: { required: 8, candidate: 7 },
  detected_education: { required: 1, candidate: 1 },
  strengths: ['Strong TypeScript foundation', 'Excellent component architecture design'],
  weaknesses: ['Lacks cloud deployment (AWS/GCP) metrics', 'Missing CI/CD workflow details'],
  score_explanation: 'Alex is a strong frontend match with well-aligned React and TypeScript experience. The score is held back by missing delivery-tool evidence and a few role-specific keywords. Add only verified deployment, testing, and CI/CD examples to improve search visibility for this Staff-level role.',
  suggestions: [
    {
      category: 'Missing Technologies',
      description: 'Current: No Docker experience is described.\nSuggested: Add Docker to your Skills section only after you have containerized an application; then describe the specific application and your contribution.\nWhy: Docker is explicitly requested for this role, but claims must be evidence-based.'
    },
    {
      category: 'Project Descriptions',
      description: 'Current: Component architecture design is mentioned without delivery workflow detail.\nSuggested: Add a project bullet describing the verified CI/CD workflow, testing approach, and deployment outcome you owned.\nWhy: Staff frontend roles expect evidence of reliable delivery practices.'
    }
  ],
  cover_letter: 'Dear Hiring Team,\n\nI am interested in the Staff React Developer opportunity at FinTech Corp. My background in React, TypeScript, and component architecture aligns with the role’s emphasis on building maintainable frontend systems.\n\nI would welcome the opportunity to discuss how my documented frontend experience can support your team’s product goals.\n\nSincerely,\nAlex Mercer',
  interview_questions: [
    { category: 'Technical Questions', question: 'How have you used component architecture to keep a React product maintainable as it grows?', suggested_answer: 'Describe a specific documented project, the component boundaries you chose, and the resulting maintainability benefit.' },
    { category: 'Resume-Based Questions', question: 'Which TypeScript practices have been most valuable in your frontend work?', suggested_answer: 'Use a real example from your resume and explain the problem, your implementation, and the observed result.' }
  ],
  mock_data_used: false
};

export default function App() {
  const [file, setFile] = useState(null);
  const [jdText, setJdText] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    if (!file) return setError('Please upload your resume PDF first.');
    if (!jdText.trim()) return setError('Please enter a job description to match against.');

    setError('');
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('job_description', jdText);

    try {
      const response = await fetch(`${API_URL}/api/analyze`, { method: 'POST', body: formData });
      if (!response.ok) {
        const errorData = await response.json();
        const message = errorData.detail || 'Failed to analyze resume. Please check backend connection.';
        if (response.status === 400) window.alert(message);
        throw new Error(message);
      }
      setResults(await response.json());
    } catch (err) {
      console.error(err);
      setError(err.message || 'Something went wrong. Please check that the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleUseSample = () => {
    setFile(new File(['Mock PDF content'], 'mock_resume.pdf', { type: 'application/pdf' }));
    setJdText('Staff React Developer role requiring React, TypeScript, Docker, GraphQL, Micro-frontends, Jest, TailwindCSS, CI/CD, and cloud deployment experience.');
  };

  const handleLoadFigmaSample = () => {
    handleUseSample();
    setError('');
    setResults(FIGMA_SAMPLE_RESULTS);
  };

  const handleReset = () => {
    setResults(null);
    setFile(null);
    setJdText('');
    setError('');
  };

  return (
    <div className="app-container">
      <Header />
      {loading && <LoadingOverlay />}

      <main className="analyzer-workspace" id="analyzer">
        <section className="input-pane">
          <div className="pane-heading">
            <span className="eyebrow">AI resume analyzer</span>
            <h1>Build a resume recruiters can scan.</h1>
            <p>Upload a PDF, add a target role, and get practical, evidence-based guidance.</p>
          </div>

          <button className="figma-sample-btn" type="button" onClick={handleLoadFigmaSample}>
            <span>✦</span> Load Figma Sample Data
          </button>

          {error && <div className="error-banner" role="alert">{error}</div>}

          <div className="input-stack">
            <UploadZone file={file} setFile={setFile} onUseSample={handleUseSample} />
            <JobDescriptionInput jdText={jdText} setJdText={setJdText} />
          </div>

          <button className="analyze-btn" onClick={handleAnalyze} disabled={!file || !jdText.trim()}>
            Analyze resume <span>→</span>
          </button>
        </section>

        <section className="results-pane" id="dashboard">
          {results ? (
            <Dashboard results={results} onReset={handleReset} />
          ) : (
            <div className="empty-results glass-panel">
              <div className="empty-results-icon">↗</div>
              <h2>Your ATS report will appear here</h2>
              <p>Load the Figma sample to explore the design, or analyze your own resume to get started.</p>
              <div className="preview-metrics">
                <span>Match score</span><span>Skills gaps</span><span>Resume rewrites</span>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
