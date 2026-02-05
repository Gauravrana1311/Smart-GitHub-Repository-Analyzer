import React from 'react';
import ScoreCard from './ScoreCard';
import SkillsChart from './SkillsChart';
import CommitTimeline from './CommitTimeline';
import RepositoryTable from './RepositoryTable';

function Dashboard({ analysisData }) {
  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>Analysis Results for: {analysisData.username}</h2>
        <p className="analyzed-date">
          Analyzed on: {new Date(analysisData.analyzed_at).toLocaleString()}
        </p>
      </div>

      <ScoreCard 
        scores={analysisData.scores}
        evaluation={analysisData.evaluation}
        profileStats={analysisData.profile_stats}
      />

      <div className="charts-section">
        <CommitTimeline commitTimeline={analysisData.commit_timeline} />
        <SkillsChart skills={analysisData.skills} />
      </div>

      <RepositoryTable repositories={analysisData.repositories} />
    </div>
  );
}

export default Dashboard;
