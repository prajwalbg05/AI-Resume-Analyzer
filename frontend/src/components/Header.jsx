import React from 'react';

export default function Header() {
  return (
    <header className="app-header">
      <div className="logo-container">
        <div className="logo-icon">R</div>
        <span className="logo-text">ResumAI</span>
      </div>
      <nav className="main-nav" aria-label="Primary navigation">
        <a href="#dashboard">Dashboard</a>
        <a className="active" href="#analyzer">Analyzer</a>
        <a href="#history">History</a>
        <a href="#settings">Settings</a>
      </nav>
      <div className="header-user">
        <span className="secure-status">Secure analysis</span>
        <span className="user-avatar" aria-label="User profile">AM</span>
      </div>
    </header>
  );
}
