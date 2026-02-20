# 🏛️ Political Analyser — Deep Intelligence Platform

A full-stack political analytics platform that transforms **any raw political dataset** (CSV/Excel) into deep strategic intelligence — complete with AI-powered scoring, risk detection, opportunity mapping, and executive-grade PDF/PPT reports.

Upload a constituency-level dataset, enter a party/candidate name, and the system will automatically classify columns, compute a **Political Health Index (PHI)** across five dimensions, detect strategic risks and opportunities, and generate tactical recommendations using AI.

---

## 📋 Features

| Feature | Description |
|---------|-------------|
| **Universal Dataset Support** | Upload any CSV or Excel file — AI automatically classifies columns into political categories |
| **Party/Candidate Branding** | Enter a party or candidate name at upload; it flows into the dashboard, PDF, and PPT |
| **5-Dimension Scoring** | Each zone scored on: Support Strength, Voter Sentiment, Mobilization, Organizational Strength, Financial Health |
| **Political Health Index (PHI)** | Composite 0–100 index per zone with health labels (Stronghold → Critical) |
| **8 Analysis Metric Cards** | Avg PHI, Strongholds, At-Risk Zones, Strongest/Weakest Dimension, PHI Spread, Risk Density, Quick Wins |
| **Interactive Health Map** | Click any zone to view its radar profile; colour-coded by health classification |
| **Radar Profile Charts** | Multi-dimensional spider chart per zone showing political strengths and vulnerabilities |
| **Risk Alert Panel** | Auto-detected risks with severity badges (Critical/High/Medium/Low) and actionable recommendations |
| **Opportunity-Effort Matrix** | Scatter plot placing each zone in Quick Wins, Strategic Investments, Maintain & Protect, or Deprioritize quadrants |
| **AI Strategic Intelligence** | LLM-generated executive summary + tactical recommendations via Groq Cloud (with rule-based fallback) |
| **PDF Report Export** | ~8-page executive-grade PDF with branded cover, charts, data tables, and methodology appendix |
| **PPT Report Export** | ~12-slide presentation with metric cards, radar charts, risk tables, and strategic recommendations |
| **Demo Dataset** | Built-in sample election data for instant exploration without uploading a file |

---

## 🏗️ Project Architecture

```
Political-Analyser/
│
├── backend/                              # FastAPI Python backend
│   ├── requirements.txt                  # Python dependencies
│   └── app/
│       ├── main.py                       # FastAPI app — endpoints & pipeline orchestrator (409 lines)
│       ├── data_ingestion.py             # CSV/Excel loader, cleaner & metadata builder
│       ├── political_column_mapper.py    # AI column classifier — Groq LLM + keyword fallback (220 lines)
│       ├── political_score_engine.py     # 5-dimension scorer + PHI + VADER sentiment (259 lines)
│       ├── strategic_pattern_engine.py   # Risk & opportunity pattern detector (253 lines)
│       ├── llm_strategy_generator.py     # AI strategy generator — 4 scenario modes (298 lines)
│       ├── report_generator.py           # PDF & PPT report builder (1175 lines)
│       ├── database.py                   # Async SQLAlchemy — SQLite session storage
│       └── __init__.py
│
├── frontend/                             # Next.js React frontend
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── src/
│       ├── pages/
│       │   ├── index.tsx                 # Main dashboard — layout & state management
│       │   ├── _app.tsx                  # Next.js app wrapper
│       │   └── _document.tsx             # Custom document head
│       ├── components/
│       │   ├── Header.tsx                # Top navigation bar with branding
│       │   ├── FileUpload.tsx            # Drag-and-drop upload + party name input
│       │   ├── AnalysisMetrics.tsx       # 8 metric cards + dimension breakdown bars
│       │   ├── PoliticalHealthMap.tsx    # Interactive zone health grid (click to select)
│       │   ├── RadarScoreChart.tsx       # Recharts radar chart for zone profiles
│       │   ├── RiskAlertPanel.tsx        # Severity-coded risk cards with recommendations
│       │   ├── OpportunityMatrix.tsx     # Scatter chart — effort vs gain quadrants
│       │   ├── TacticalPanel.tsx         # AI strategy & tactical recommendation cards
│       │   └── ExportPanel.tsx           # PDF & PPT download buttons
│       ├── lib/
│       │   └── api.ts                    # Axios API client + TypeScript interfaces
│       └── styles/
│           └── globals.css               # Tailwind base + custom light theme
│
├── sample_election_data.csv              # Built-in demo dataset
├── setup.bat                             # One-click environment setup (Windows)
├── start_backend.bat                     # Launch backend server
├── start_frontend.bat                    # Launch frontend dev server
└── README.md
```

---

## ⚙️ How It Works — Analysis Pipeline

When a file is uploaded, the backend executes a **5-step pipeline**:

### Step 1 — AI Column Classification
**Module:** `political_column_mapper.py`

Sends column metadata (name, dtype, sample values) to the **Groq Cloud LLM** (`llama-3.3-70b-versatile`) which classifies each column into one of 8 political categories:
> Electoral Performance · Voter Sentiment · Outreach & Mobilization · Fundraising · Organizational Strength · Demographics · Geographic Identifiers · Other

Falls back to **keyword-based heuristics** if the LLM is unavailable.

### Step 2 — Geographic Detection
**Module:** `political_score_engine.py`

Automatically identifies the geographic grouping column (constituency, ward, district, etc.) from the classified column groups.

### Step 3 — Political Score Computation
**Module:** `political_score_engine.py`

For each geographic zone, computes 5 dimension scores (0–100):

| Dimension | Weight | Method |
|-----------|--------|--------|
| Support Strength | 30% | Min-max normalization of electoral performance columns |
| Voter Sentiment | 20% | VADER sentiment analysis on text + numeric satisfaction ratings |
| Mobilization Reach | 20% | Outreach activity metrics (rallies, door visits, turnout) |
| Organizational Strength | 15% | Volunteer counts, booth agents, committee presence |
| Financial Health | 15% | Fundraising vs expenditure balance |

Combined into a **Political Health Index (PHI)** with health labels:
> **Stronghold** (≥75) → **Favorable** (60–74) → **Competitive** (40–59) → **Vulnerable** (25–39) → **Critical** (<25)

### Step 4 — Strategic Pattern Detection
**Module:** `strategic_pattern_engine.py`

Rule-based engine flags:
- **6 Risk Types:** Support erosion, sentiment crisis, mobilization gap, organizational weakness, financial strain, retention risk
- **4 Opportunity Types:** Swing zones, expansion targets, consolidation opportunities, quick wins
- **Opportunity Matrix:** Each zone plotted on effort-required vs gain-potential axes into 4 quadrants

### Step 5 — AI Strategy Generation
**Module:** `llm_strategy_generator.py`

Sends a comprehensive political context prompt to **Groq Cloud API** for:
- Executive summary & overall health assessment
- Tactical recommendations with priority, target zones, and expected impact

Supports 4 scenario modes: `balanced`, `defensive`, `expansion`, `swing consolidation`.  
Falls back to rule-based generation if the API key is missing or unavailable.

---

## 🚀 How to Run

### Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **Groq API Key** (free at [console.groq.com](https://console.groq.com)) — optional, the system works without it using rule-based fallbacks

### Quick Start (Windows)

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/Political-Analyser.git
cd Political-Analyser

# 2. Run the one-click setup (creates venv + installs all dependencies)
setup.bat

# 3. (Optional) Create a .env file in /backend with your Groq API key
echo GROQ_API_KEY=your_key_here > backend/.env

# 4. Start backend (Terminal 1)
start_backend.bat

# 5. Start frontend (Terminal 2)
start_frontend.bat
```

### Manual Setup

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt

# Frontend
cd frontend
npm install

# Run backend
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run frontend (separate terminal)
cd frontend
npm run dev
```

### Access

| Service | URL |
|---------|-----|
| **Frontend Dashboard** | http://localhost:3000 |
| **Backend API** | http://localhost:8000 |
| **Health Check** | http://localhost:8000/api/health |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload` | Upload CSV/Excel file + optional `party_name` form field |
| `POST` | `/api/upload-demo` | Load built-in demo dataset with optional `party_name` |
| `POST` | `/api/scenario` | Re-generate strategy with a different scenario mode |
| `POST` | `/api/simulate` | What-if turnout change simulation |
| `GET`  | `/api/session/{id}` | Retrieve stored session results |
| `GET`  | `/api/session/{id}/export/pdf` | Download PDF report |
| `GET`  | `/api/session/{id}/export/ppt` | Download PPT presentation |
| `GET`  | `/api/health` | Health check |

---

## 🛠️ Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | Next.js 14, React 18, TypeScript, Tailwind CSS, Recharts, Framer Motion, Axios |
| **Backend** | FastAPI, Pydantic, Uvicorn, Python 3.11 |
| **Data Processing** | Pandas, NumPy, scikit-learn |
| **Sentiment Analysis** | VADER (vaderSentiment) |
| **AI / LLM** | Groq Cloud API — `llama-3.3-70b-versatile` |
| **Database** | SQLAlchemy 2.0 (async), aiosqlite, SQLite |
| **Report Generation** | ReportLab (PDF), python-pptx (PPT), Matplotlib (charts) |

---

## 📄 Report Exports

### PDF Report (~8 pages)
- Branded cover page with party name, dataset info, and key metrics
- Executive summary with health assessment
- Zone health ranking chart + distribution pie chart
- Detailed zone score table with colour-coded PHI cells
- Dimension deep dive with bar charts and explanations
- Radar profiles for top zones
- Risk analysis table with severity and recommendations
- Opportunity-effort matrix chart with quadrant strategy table
- Strategic recommendations & methodology appendix

### PPT Presentation (~12 slides)
- Professional cover slide with party branding
- 8 key metric boxes overview
- Zone health rankings + distribution
- Dimension score analysis with explanations
- Zone dimension comparison (grouped bar chart)
- Radar profile slides (2 zones per slide)
- Risk alerts summary
- Opportunity-effort matrix with quadrant breakdown
- Strategic recommendations & closing slide

---

## 📂 Sample Data Format

The system accepts **any** CSV/Excel with political data. Example structure:

| Constituency | Party_Votes | Opposition_Votes | Satisfaction_Rating | Volunteers | Funds_Raised |
|-------------|-------------|-------------------|--------------------:|------------|-------------|
| Ward A | 12500 | 8700 | 4.2 | 45 | 250000 |
| Ward B | 9800 | 11200 | 3.1 | 22 | 180000 |

> The AI column classifier handles any column naming convention — no specific format required.

---

## 🎯 Demo Walkthrough

1. Open **http://localhost:3000**
2. Enter a **party/candidate name** (e.g. "Democratic Alliance")
3. Click **"Launch Demo Dataset"** or drag-and-drop your own CSV
4. Explore the dashboard:
   - 8 metric cards with explanations
   - Interactive health map (click zones for radar profiles)
   - Risk alerts with recommendations
   - Opportunity-effort matrix
   - AI strategic intelligence panel
5. Click **Export PDF** or **Export PPT** to download reports
