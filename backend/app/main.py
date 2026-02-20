"""
Main FastAPI Application — Political Analyser

Endpoints:
  POST /api/upload          — Upload any CSV/Excel political dataset
  POST /api/upload-demo     — Load built-in demo dataset
  POST /api/scenario        — Re-analyze with scenario mode
  POST /api/simulate        — What-if turnout simulation
  GET  /api/session/{id}    — Retrieve session results
  GET  /api/session/{id}/export/pdf  — PDF report
  GET  /api/session/{id}/export/ppt  — PPT report
  GET  /api/health          — Health check
"""

import os
import uuid
import json
import random
from datetime import datetime

import pandas as pd
import numpy as np
from fastapi import FastAPI, File, UploadFile, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional

from app.database import init_db, get_db, AnalysisSession
from app.data_ingestion import ingest_file, build_metadata
from app.political_column_mapper import map_columns, group_columns_by_category
from app.political_score_engine import (
    detect_geo_column, compute_political_scores, apply_turnout_simulation,
)
from app.strategic_pattern_engine import detect_patterns
from app.llm_strategy_generator import generate_strategy
from app.report_generator import generate_pdf, generate_ppt

load_dotenv()

app = FastAPI(
    title="Political Analyser",
    description="Converts raw political datasets into deep strategic intelligence.",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session cache (keyed by session_id)
_sessions: dict = {}
# Store DataFrames separately for simulation
_dataframes: dict = {}


@app.on_event("startup")
async def startup():
    await init_db()
    print("✅ Political Analyser database initialized")


# ======================== MODELS ========================

class ScenarioRequest(BaseModel):
    session_id: str
    scenario: str  # balanced | defensive | expansion | swing

class SimulateRequest(BaseModel):
    session_id: str
    turnout_change_pct: float  # e.g., 5.0 for +5%, -3.0 for -3%


# ======================== UPLOAD ========================

@app.post("/api/upload")
async def upload_data(
    file: UploadFile = File(...),
    party_name: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    """Upload any CSV/Excel dataset for political analysis."""
    if not file.filename:
        raise HTTPException(400, "No file provided.")
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(400, "Only CSV and Excel files are supported.")

    content = await file.read()
    try:
        df, metadata = ingest_file(content, file.filename)
    except Exception as e:
        raise HTTPException(400, f"Error reading file: {e}")

    if len(df) == 0:
        raise HTTPException(400, "File contains no data.")

    metadata["party_name"] = party_name.strip() if party_name else ""

    session_id = str(uuid.uuid4())[:12]
    results = _run_full_analysis(df, metadata, session_id)

    _sessions[session_id] = results
    _dataframes[session_id] = df
    await _store_session(db, session_id, results, metadata)

    return results


class DemoRequest(BaseModel):
    party_name: str = ""

@app.post("/api/upload-demo")
async def upload_demo(req: DemoRequest = DemoRequest(), db: AsyncSession = Depends(get_db)):
    """Load built-in demo political dataset."""
    sample_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "sample_election_data.csv"
    )
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)
        filename = "sample_election_data.csv"
    else:
        df = _generate_demo_data()
        filename = "war_room_demo_data.csv"

    df = df.dropna(axis=1, how="all")
    metadata = build_metadata(df, filename)
    metadata["party_name"] = req.party_name.strip() if req.party_name else ""
    session_id = str(uuid.uuid4())[:12]
    results = _run_full_analysis(df, metadata, session_id)

    _sessions[session_id] = results
    _dataframes[session_id] = df
    await _store_session(db, session_id, results, metadata)

    return results


# ======================== SCENARIO & SIMULATION ========================

@app.post("/api/scenario")
async def analyze_scenario(req: ScenarioRequest):
    """Re-generate strategy with a different scenario mode."""
    if req.session_id not in _sessions:
        raise HTTPException(404, "Session not found. Upload data first.")

    data = _sessions[req.session_id]
    scores = data["political_scores"]
    patterns = data["strategic_patterns"]
    mapping = data["column_mapping"]
    metadata = data["metadata"]

    new_strategy = generate_strategy(scores, patterns, mapping, metadata, scenario=req.scenario)

    # Update cached session
    data["strategy"] = new_strategy
    _sessions[req.session_id] = data

    return {"strategy": new_strategy, "scenario": req.scenario}


@app.post("/api/simulate")
async def simulate(req: SimulateRequest):
    """What-if: simulate turnout change and return comparison."""
    if req.session_id not in _sessions:
        raise HTTPException(404, "Session not found.")

    scores = _sessions[req.session_id]["political_scores"]
    comparison = apply_turnout_simulation(scores, req.turnout_change_pct)
    return comparison


# ======================== SESSION ========================

@app.get("/api/session/{session_id}")
async def get_session(session_id: str, db: AsyncSession = Depends(get_db)):
    if session_id in _sessions:
        return _sessions[session_id]

    result = await db.execute(
        select(AnalysisSession).where(AnalysisSession.session_id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found.")
    return json.loads(session.results_json)


# ======================== EXPORT ========================

@app.get("/api/session/{session_id}/export/pdf")
async def export_pdf(session_id: str, db: AsyncSession = Depends(get_db)):
    data = await _get_data(session_id, db)
    pdf = generate_pdf(data)
    return StreamingResponse(
        pdf, media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=political_analysis_{session_id}.pdf"},
    )


@app.get("/api/session/{session_id}/export/ppt")
async def export_ppt(session_id: str, db: AsyncSession = Depends(get_db)):
    data = await _get_data(session_id, db)
    ppt = generate_ppt(data)
    return StreamingResponse(
        ppt,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f"attachment; filename=political_analysis_{session_id}.pptx"},
    )


@app.get("/api/health")
async def health():
    return {"status": "operational", "platform": "Political Analyser", "timestamp": datetime.now().isoformat()}


# ======================== CORE ANALYSIS PIPELINE ========================

def _run_full_analysis(df: pd.DataFrame, metadata: dict, session_id: str) -> dict:
    """
    Complete analysis pipeline:
    1. AI column mapping → political meaning layer
    2. Score engine → 5 dimensions + PHI
    3. Pattern engine → risks + opportunities
    4. LLM strategy → tactical recommendations
    """
    print(f"🔍 ANALYSER: Processing {metadata['filename']} ({metadata['row_count']} rows, {metadata['column_count']} cols)")

    # Step 1: Political column mapping (LLM)
    print("  🧠 Step 1: AI column classification...")
    column_mapping = map_columns(metadata["columns"])
    column_groups = group_columns_by_category(column_mapping)

    for cat, cols in column_groups.items():
        if cols:
            print(f"    {cat}: {cols}")

    # Step 2: Detect geographic column
    geo_column = detect_geo_column(df, column_groups)
    print(f"  📍 Geographic grouping: '{geo_column}'")

    # Step 3: Compute political scores
    print("  📊 Step 2: Computing political scores...")
    political_scores = compute_political_scores(df, column_groups, geo_column)
    n_areas = political_scores["total_areas"]
    n_dims = len(political_scores["available_scores"])
    print(f"    {n_areas} zones scored across {n_dims} dimensions")

    # Step 4: Strategic pattern detection
    print("  🎯 Step 3: Detecting strategic patterns...")
    strategic_patterns = detect_patterns(political_scores["area_scores"])
    print(f"    {strategic_patterns['total_risks']} risks, {strategic_patterns['total_opportunities']} opportunities")

    # Step 5: LLM strategy generation
    print("  🤖 Step 4: Generating AI strategy...")
    strategy = generate_strategy(
        political_scores, strategic_patterns, column_mapping, metadata, scenario="balanced"
    )
    print(f"    Strategy source: {strategy.get('source', 'unknown')}")

    print(f"  ✅ Analysis complete for session {session_id}")

    return {
        "session_id": session_id,
        "metadata": metadata,
        "column_mapping": column_mapping,
        "column_groups": column_groups,
        "political_scores": political_scores,
        "strategic_patterns": strategic_patterns,
        "strategy": strategy,
    }


# ======================== DEMO DATA ========================

def _generate_demo_data() -> pd.DataFrame:
    """Generate rich demo political dataset with clear strategic patterns."""
    PROFILES = {
        "Rajpur":       {"type": "stronghold",      "constituency": "Metro East"},
        "Mahanagar":    {"type": "stronghold",      "constituency": "Metro East"},
        "Civil Lines":  {"type": "competitive",     "constituency": "Metro East"},
        "Aminabad":     {"type": "weak",            "constituency": "Metro West"},
        "Gomtinagar":   {"type": "mobilization_gap","constituency": "Metro East"},
        "Aliganj":      {"type": "sentiment_risk",  "constituency": "Metro West"},
        "Husainabad":   {"type": "opportunity",     "constituency": "Metro West"},
        "Vikas Nagar":  {"type": "competitive",     "constituency": "Metro West"},
        "Indira Nagar": {"type": "stronghold",      "constituency": "Metro East"},
        "Chowk":        {"type": "weak",            "constituency": "Metro West"},
    }

    FEEDBACK = {
        "stronghold": [
            "Excellent work by local leadership, roads and infrastructure much improved.",
            "MLA is very responsive, party workers are active in our area.",
            "Good governance visible, schools and hospitals improved.",
            "We have seen real development. Strongly support the current leadership.",
        ],
        "competitive": [
            "Some improvements but more work needed on water supply.",
            "Things are average, both sides have their strengths.",
            "Mixed feelings — development is there but slow pace concerns us.",
        ],
        "weak": [
            "Nothing has changed in years. Corruption is rampant everywhere.",
            "No jobs, no infrastructure. Broken promises from all politicians.",
            "We feel completely ignored. Nobody listens to our problems.",
            "Terrible governance. Basic services like water and electricity unreliable.",
        ],
        "mobilization_gap": [
            "We support the party ideology but no one comes to ask for our vote.",
            "Party is good but local workers are inactive and absent.",
            "We would vote for them, but there's no campaign activity in our area at all.",
        ],
        "sentiment_risk": [
            "Used to support them but too many broken promises. Very disappointed.",
            "Shifting allegiance — the opposition is doing more visible work now.",
            "Lost trust. Will reconsider our vote this time around.",
        ],
        "opportunity": [
            "Opposition area, but national policies are very appealing to us.",
            "If they campaigned here, many people would switch their vote.",
            "We like the party's vision but they never visit our locality.",
        ],
    }

    rows = []
    for ward, profile in PROFILES.items():
        ptype = profile["type"]
        const = profile["constituency"]

        for i in range(6):  # 6 booths per ward
            row = _gen_booth_row(ward, const, ptype, i, FEEDBACK[ptype])
            rows.append(row)

    return pd.DataFrame(rows)


def _gen_booth_row(ward, constituency, profile, idx, feedback_pool):
    """Generate one booth row matching the political profile."""
    r = random.Random(hash(f"{ward}_{idx}"))

    base = {
        "stronghold":       {"votes_a": (500, 800), "votes_b": (100, 300), "sat": (7, 10), "turnout": (65, 90), "vol": (15, 30), "fund": (80000, 200000), "visits": (80, 150)},
        "competitive":      {"votes_a": (300, 500), "votes_b": (250, 500), "sat": (5, 7),  "turnout": (55, 75), "vol": (8, 15),  "fund": (40000, 100000), "visits": (40, 80)},
        "weak":             {"votes_a": (100, 250), "votes_b": (400, 700), "sat": (2, 4),  "turnout": (40, 60), "vol": (2, 8),   "fund": (10000, 40000),  "visits": (10, 30)},
        "mobilization_gap": {"votes_a": (350, 600), "votes_b": (200, 400), "sat": (6, 8),  "turnout": (35, 50), "vol": (3, 7),   "fund": (50000, 120000), "visits": (10, 25)},
        "sentiment_risk":   {"votes_a": (300, 550), "votes_b": (250, 450), "sat": (2, 5),  "turnout": (50, 70), "vol": (5, 12),  "fund": (30000, 80000),  "visits": (30, 60)},
        "opportunity":      {"votes_a": (150, 300), "votes_b": (350, 600), "sat": (6, 9),  "turnout": (50, 70), "vol": (4, 10),  "fund": (20000, 60000),  "visits": (15, 40)},
    }[profile]

    voters = r.randint(800, 2500)
    va = r.randint(*base["votes_a"])
    vb = r.randint(*base["votes_b"])

    return {
        "booth_id": f"{ward[:3].upper()}_{idx+1:02d}",
        "ward": ward,
        "constituency": constituency,
        "total_voters": voters,
        "votes_party_a": va,
        "votes_party_b": vb,
        "prev_votes_party_a": r.randint(int(va * 0.8), int(va * 1.3)),
        "prev_votes_party_b": r.randint(int(vb * 0.8), int(vb * 1.3)),
        "turnout_percent": round(r.uniform(*base["turnout"]), 1),
        "satisfaction_rating": round(r.uniform(*base["sat"]), 1),
        "door_to_door_visits": r.randint(*base["visits"]),
        "rallies_attended": r.randint(0, 5),
        "digital_reach_score": round(r.uniform(20, 90), 1),
        "active_volunteers": r.randint(*base["vol"]),
        "booth_agents_present": r.randint(1, max(2, base["vol"][1] // 3)),
        "local_funds_collected": round(r.uniform(*base["fund"]), 2),
        "campaign_expenditure": round(r.uniform(base["fund"][0] * 0.5, base["fund"][1] * 0.7), 2),
        "youth_voter_percent": round(r.uniform(25, 55), 1),
        "literacy_rate": round(r.uniform(60, 95), 1),
        "field_feedback": r.choice(feedback_pool),
    }


# ======================== HELPERS ========================

async def _store_session(db: AsyncSession, session_id: str, results: dict, metadata: dict):
    session = AnalysisSession(
        session_id=session_id,
        filename=metadata["filename"],
        row_count=metadata["row_count"],
        column_count=metadata["column_count"],
        results_json=json.dumps(results, default=str),
    )
    db.add(session)
    await db.commit()


async def _get_data(session_id: str, db: AsyncSession) -> dict:
    if session_id in _sessions:
        return _sessions[session_id]
    result = await db.execute(
        select(AnalysisSession).where(AnalysisSession.session_id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found.")
    return json.loads(session.results_json)
