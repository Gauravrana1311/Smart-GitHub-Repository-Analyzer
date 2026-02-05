import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function CommitTimeline({ commitTimeline }) {
  const commitsByMonth = {};
  
  commitTimeline.forEach(commit => {
    const date = new Date(commit.date);
    const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
    commitsByMonth[monthKey] = (commitsByMonth[monthKey] || 0) + 1;
  });

  const chartData = Object.entries(commitsByMonth)
    .map(([month, count]) => ({ month, commits: count }))
    .sort((a, b) => a.month.localeCompare(b.month));

  return (
    <div className="commit-timeline">
      <h3>Commit Activity Timeline</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis />
          <Tooltip />
          <Line 
            type="monotone" 
            dataKey="commits" 
            stroke="#6366f1" 
            strokeWidth={2}
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default CommitTimeline;
