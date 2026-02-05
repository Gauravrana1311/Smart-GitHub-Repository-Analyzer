import React, { useState } from 'react';

function SearchForm({ onAnalyze, loading }) {
  const [username, setUsername] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (username.trim()) {
      onAnalyze(username.trim());
    }
  };

  return (
    <div className="search-form">
      <h1>GitHub Repository Analyzer for Hiring</h1>
      <p className="subtitle">
        Objectively evaluate developers based on their GitHub activity
      </p>
      
      <form onSubmit={handleSubmit}>
        <div className="input-group">
          <input
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Enter GitHub username"
            disabled={loading}
            className="username-input"
          />
          <button 
            type="submit" 
            disabled={loading || !username.trim()}
            className="analyze-button"
          >
            {loading ? 'Analyzing...' : 'Analyze Profile'}
          </button>
        </div>
      </form>
      
      {loading && (
        <div className="loading-message">
          <div className="spinner"></div>
          <p>Analyzing GitHub profile... This may take a minute.</p>
        </div>
      )}
    </div>
  );
}

export default SearchForm;
