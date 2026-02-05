import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from 'recharts';

function SkillsChart({ skills }) {
  const skillsArray = Object.entries(skills).map(([name, data]) => ({
    name,
    repos: data.repos_used,
    level: data.level,
    category: data.category
  }));

  skillsArray.sort((a, b) => b.repos - a.repos);
  const topSkills = skillsArray.slice(0, 15);

  const getColorByLevel = (level) => {
    if (level === 'Advanced') return '#10b981';
    if (level === 'Intermediate') return '#f59e0b';
    return '#6366f1';
  };

  return (
    <div className="skills-chart">
      <h3>Top Skills Distribution</h3>
      <ResponsiveContainer width="100%" height={400}>
        <BarChart data={topSkills}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="name" 
            angle={-45} 
            textAnchor="end" 
            height={100}
          />
          <YAxis label={{ value: 'Repositories Used', angle: -90, position: 'insideLeft' }} />
          <Tooltip />
          <Legend />
          <Bar dataKey="repos" name="Repos Used">
            {topSkills.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={getColorByLevel(entry.level)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      
      <div className="skills-grid">
        {skillsArray.map((skill) => (
          <div key={skill.name} className="skill-badge">
            <span className="skill-name">{skill.name}</span>
            <span className={`skill-level level-${skill.level.toLowerCase()}`}>
              {skill.level}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default SkillsChart;
