## 🚀 Smart GitHub Repository Analyzer for Hiring
```
An AI-powered system that objectively evaluates developers' coding skills by analyzing their GitHub profiles. Transform raw repository data into actionable hiring insights with transparent, explainable scoring.
```

### 🎯 Problem Statement
```
Traditional resume-based hiring has critical flaws:

❌ Skills are easily exaggerated
❌ Real coding ability is hard to verify
❌ Project quality is unclear
❌ Commit activity can be manipulated

This system solves these problems by providing fair, data-driven developer evaluation.
```

### ✨ Key Features
```
1. Comprehensive Analysis
📊 Project quality scoring (organization, documentation)
📈 Commit consistency tracking (activity patterns, regularity)
🔍 Authenticity detection (genuine work vs. inflated metrics)
🛠️ Automatic skill detection (languages, frameworks, tools)

2. Fair Evaluation Logic
✅ Rewards complete, polished projects uploaded at once
✅ Distinguishes legitimate bulk uploads from fake activity
✅ Values code quality over commit quantity
✅ Adapts to different development styles

3. Transparent Scoring
Weighted scoring system (customizable)
Clear strengths and weaknesses identification
Explainable hiring recommendations
No black-box algorithms

4. Interactive Dashboard
Real-time GitHub data collection
Visual commit timeline analysis
Dynamic skill distribution charts
Repository-wise quality breakdown
```

### Tech Stack:
```
## Backend: 
Python, FastAPI, Pandas, NumPy, SQLAlchemy

## Frontend: 
React.js, Recharts, Axios

## Database: 
SQLite

## API: 
GitHub REST API
```

### 📊 Scoring Algorithm
```
Overall Score = Weighted Sum of 4 Components

| Component          | Weight | What It Measures                                        |
| ------------------ | ------ | ------------------------------------------------------- |
| Project Quality    | 35%    | Code volume, structure, documentation, originality      |
| Commit Consistency | 25%    | Regular activity, coding patterns, project completion   |
| Authenticity       | 25%    | Original work, meaningful contributions, genuine effort |
| Skill Diversity    | 15%    | Breadth of technologies, skill levels                   |

## Hiring Recommendations

75-100: 🟢 Strong Hire
50-74: 🟡 Consider
0-49: 🔴 Not Recommended
```

### 🚀 Quick Start
```
1. Clone Repository
```git clone https://github.com/Gauravrana1311/Smart-GitHub-Repository-Analyzer.git```
```cd Smart GitHub Repository Analyzer```

2. Backend Setup
```cd backend```
```python -m venv venv```

# Activate virtual environment
```source venv/bin/activate```  # Mac/Linux
```venv\Scripts\activate```    # Windows

# Install dependencies
```pip install -r requirements.txt```

# Create .env file
```echo "GITHUB_TOKEN=your_github_token_here" > .env```

# Run backend
```python main.py```

3. Frontend Setup
```cd frontend```
```npm install```
```npm start```

4. Get GitHub Token

Go to GitHub Settings → Tokens
Generate new token (classic)
Select scopes: repo, read:user, user:email
Copy token to backend/.env
```

### 👨‍💻 Author
```
Gaurav Singh Rana
GitHub -- https://github.com/Gauravrana1311 
LinkedIn -- www.linkedin.com/in/gaurav-singh-rana-a53269249
```