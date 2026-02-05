import React, { useState } from 'react';
import './styles/App.css';
import SearchForm from './components/SearchForm';
import Dashboard from './components/Dashboard';
import { analyzeGitHubProfile } from './services/api';

function App() {
  const [loading, setLoading] = useState(false);
  const [analysisData, setAnalysisData] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async (username) => {
    setLoading(true);
    setError(null);
    setAnalysisData(null);

    try {
      const data = await analyzeGitHubProfile(username);
      setAnalysisData(data);
    } catch (err) {
      setError(err.detail || 'Failed to analyze profile');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <SearchForm onAnalyze={handleAnalyze} loading={loading} />
      
      {error && (
        <div className="error-message">
          <p>❌ {error}</p>
        </div>
      )}

      {analysisData && !loading && (
        <Dashboard analysisData={analysisData} />
      )}
    </div>
  );
}

export default App;
