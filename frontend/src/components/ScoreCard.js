import React from 'react';

function ScoreCard({ scores, evaluation, profileStats }) {
  const getScoreColor = (score) => {
    if (score >= 75) return '#10b981';
    if (score >= 50) return '#f59e0b';
    return '#ef4444';
  };

  const getRecommendationStyle = (recommendation) => {
    if (recommendation === 'Strong Hire') return 'recommendation-strong';
    if (recommendation === 'Consider') return 'recommendation-consider';
    return 'recommendation-not';
  };

  return (
    <div className="score-card">
      <div className="overall-score">
        <h2>Overall Score</h2>
        <div 
          className="score-circle"
          style={{ borderColor: getScoreColor(scores.overall_score) }}
        >
          <span className="score-value">{scores.overall_score}</span>
          <span className="score-max">/100</span>
        </div>
        <div className={`recommendation ${getRecommendationStyle(evaluation.hiring_recommendation)}`}>
          {evaluation.hiring_recommendation}
        </div>
      </div>

      <div className="component-scores">
        <h3>Component Scores</h3>
        {Object.entries(scores.component_scores).map(([key, value]) => (
          <div key={key} className="score-item">
            <div className="score-label">
              {key.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
            </div>
            <div className="score-bar-container">
              <div 
                className="score-bar"
                style={{ 
                  width: `${value}%`,
                  backgroundColor: getScoreColor(value)
                }}
              ></div>
              <span className="score-text">{value.toFixed(1)}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="profile-stats">
        <h3>Profile Statistics</h3>
        <div className="stats-grid">
          <div className="stat-item">
            <span className="stat-value">{profileStats.total_repositories}</span>
            <span className="stat-label">Repositories</span>
          </div>
          <div className="stat-item">
            <span className="stat-value">{profileStats.total_commits}</span>
            <span className="stat-label">Total Commits</span>
          </div>
          <div className="stat-item">
            <span className="stat-value">{Math.floor(profileStats.account_age_days / 365)}</span>
            <span className="stat-label">Years on GitHub</span>
          </div>
        </div>
      </div>

      <div className="strengths-weaknesses">
        <div className="strengths">
          <h3>✓ Strengths</h3>
          {evaluation.strengths && evaluation.strengths.length > 0 ? (
            <ul>
              {evaluation.strengths.map((strength, index) => (
                <li key={index}>{strength}</li>
              ))}
            </ul>
          ) : (
            <p style={{ color: '#065f46', padding: '10px 0' }}>No specific strengths identified</p>
          )}
        </div>
        <div className="weaknesses">
          <h3>⚠ Areas for Improvement</h3>
          {evaluation.weaknesses && evaluation.weaknesses.length > 0 ? (
            <ul>
              {evaluation.weaknesses.map((weakness, index) => (
                <li key={index}>{weakness}</li>
              ))}
            </ul>
          ) : (
            <p style={{ color: '#991b1b', padding: '10px 0', fontWeight: '600' }}>
              No areas for improvement - Excellent profile! 🎉
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

export default ScoreCard;
