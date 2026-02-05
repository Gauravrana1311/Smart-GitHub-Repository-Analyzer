import React from 'react';

function RepositoryTable({ repositories }) {
  const sortedRepos = [...repositories].sort((a, b) => b.quality_score - a.quality_score);

  return (
    <div className="repository-table">
      <h3>Repository Analysis</h3>
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Repository</th>
              <th>Quality Score</th>
              <th>Language</th>
              <th>Stars</th>
              <th>Commits</th>
              <th>Type</th>
            </tr>
          </thead>
          <tbody>
            {sortedRepos.map((repo) => (
              <tr key={repo.name}>
                <td className="repo-name">{repo.name}</td>
                <td>
                  <div className="quality-score-cell">
                    <span className={`score ${repo.quality_score >= 70 ? 'high' : repo.quality_score >= 50 ? 'medium' : 'low'}`}>
                      {repo.quality_score.toFixed(1)}
                    </span>
                  </div>
                </td>
                <td>{repo.primary_language || 'N/A'}</td>
                <td>{repo.stars}</td>
                <td>{repo.commits}</td>
                <td>
                  <span className={`type-badge ${repo.is_fork ? 'fork' : 'original'}`}>
                    {repo.is_fork ? 'Fork' : 'Original'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default RepositoryTable;
