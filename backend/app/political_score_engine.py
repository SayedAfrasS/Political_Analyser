"""
Political Score Engine
Computes 5 composite political indices per geographic unit
and combines them into a Political Health Index (PHI).
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_vader = SentimentIntensityAnalyzer()

# PHI weight distribution (sums to 1.0)
SCORE_WEIGHTS = {
    "support_score": 0.30,
    "sentiment_score": 0.20,
    "mobilization_score": 0.20,
    "org_strength_score": 0.15,
    "finance_score": 0.15,
}

DIMENSION_MAP = {
    "support_score": "ELECTORAL_PERFORMANCE",
    "sentiment_score": "VOTER_SENTIMENT",
    "mobilization_score": "OUTREACH_MOBILIZATION",
    "org_strength_score": "ORGANIZATIONAL_STRENGTH",
    "finance_score": "FUNDRAISING",
}

DIMENSION_DISPLAY = {
    "support_score": "Electoral Performance",
    "sentiment_score": "Voter Sentiment",
    "mobilization_score": "Outreach & Mobilization",
    "org_strength_score": "Organizational Strength",
    "finance_score": "Financial Strength",
}


def detect_geo_column(df: pd.DataFrame, column_groups: Dict[str, List[str]]) -> str:
    """
    Pick the best geographic column for grouping.
    Prefers moderate cardinality (5-30 groups) for actionable insights.
    """
    geo_cols = column_groups.get("GEOGRAPHIC_IDENTIFIER", [])
    candidates = [c for c in geo_cols if c in df.columns]

    if not candidates:
        # Fallback: first object column with moderate cardinality
        for col in df.columns:
            if df[col].dtype == "object" and 3 <= df[col].nunique() <= 50:
                return col
        return df.columns[0]

    # Score by distance from ideal cardinality (15)
    best = candidates[0]
    best_dist = float("inf")
    for col in candidates:
        n = df[col].nunique()
        dist = abs(n - 15) if n >= 3 else 999
        if dist < best_dist:
            best_dist = dist
            best = col

    return best


def compute_political_scores(
    df: pd.DataFrame,
    column_groups: Dict[str, List[str]],
    geo_column: str,
) -> Dict[str, Any]:
    """
    Main scoring function.
    1. Compute per-column, per-area raw means
    2. Normalize each column across areas to [0, 1]
    3. Average normalized columns per dimension per area → dimension score 0-100
    4. Compute PHI from available dimension scores
    """
    areas = df[geo_column].dropna().unique().tolist()
    area_strs = [str(a) for a in areas]

    # Step 1 & 2: column-level normalized values per area
    col_normed: Dict[str, Dict[str, float]] = {}  # {col: {area: 0-1}}

    for score_key, category in DIMENSION_MAP.items():
        for col in column_groups.get(category, []):
            if col not in df.columns or col == geo_column:
                continue

            area_means: Dict[str, float] = {}
            is_text_sentiment = (
                category == "VOTER_SENTIMENT"
                and not pd.api.types.is_numeric_dtype(df[col])
            )

            for area in areas:
                area_df = df[df[geo_column] == area]
                if is_text_sentiment:
                    texts = area_df[col].dropna().astype(str)
                    texts = texts[texts.str.strip() != ""]
                    if len(texts) > 0:
                        compounds = texts.apply(
                            lambda t: _vader.polarity_scores(t)["compound"]
                        )
                        area_means[str(area)] = (compounds.mean() + 1) * 50
                else:
                    vals = pd.to_numeric(area_df[col], errors="coerce").dropna()
                    if len(vals) > 0:
                        area_means[str(area)] = float(vals.mean())

            if not area_means:
                continue

            # Min-max normalize across areas
            vals_list = list(area_means.values())
            mn, mx = min(vals_list), max(vals_list)
            rng = mx - mn
            if rng > 0:
                col_normed[col] = {a: (v - mn) / rng for a, v in area_means.items()}
            else:
                col_normed[col] = {a: 0.5 for a in area_means}

    # Step 3: Aggregate dimension scores per area
    area_scores: Dict[str, Dict[str, Any]] = {}
    for area in areas:
        area_scores[str(area)] = {
            "area_name": str(area),
            "row_count": int((df[geo_column] == area).sum()),
        }

    available_dims: List[str] = []

    for score_key, category in DIMENSION_MAP.items():
        cat_cols = [c for c in column_groups.get(category, []) if c in col_normed]
        if not cat_cols:
            for a in area_strs:
                area_scores[a][score_key] = None
            continue

        available_dims.append(score_key)

        for a in area_strs:
            vals = [col_normed[c][a] for c in cat_cols if a in col_normed[c]]
            if vals:
                area_scores[a][score_key] = round(np.mean(vals) * 100, 1)
            else:
                area_scores[a][score_key] = None

    # Step 4: Compute PHI
    for a in area_strs:
        area_scores[a]["political_health_index"] = _compute_phi(
            area_scores[a], available_dims
        )
        # Health classification
        phi = area_scores[a]["political_health_index"]
        area_scores[a]["health_label"] = _classify_health(phi)

    # Build warnings
    warnings: List[str] = []
    for key, display in DIMENSION_DISPLAY.items():
        if key not in available_dims:
            warnings.append(f"{display} data not available — {display} Score omitted.")

    results = sorted(
        area_scores.values(),
        key=lambda x: x.get("political_health_index") or 0,
        reverse=True,
    )

    return {
        "area_scores": results,
        "available_scores": available_dims,
        "geo_column": geo_column,
        "total_areas": len(areas),
        "warnings": warnings,
    }


def _compute_phi(area_data: Dict, available_dims: List[str]) -> Optional[float]:
    """Compute weighted Political Health Index from available scores."""
    total_weight = 0.0
    weighted_sum = 0.0

    for dim in available_dims:
        score = area_data.get(dim)
        if score is not None:
            w = SCORE_WEIGHTS.get(dim, 0.2)
            weighted_sum += score * w
            total_weight += w

    if total_weight > 0:
        return round(weighted_sum / total_weight, 1)
    return None


def _classify_health(phi: Optional[float]) -> str:
    """Classify PHI into a human-readable health label."""
    if phi is None:
        return "unknown"
    if phi >= 75:
        return "stronghold"
    elif phi >= 55:
        return "favorable"
    elif phi >= 40:
        return "competitive"
    elif phi >= 25:
        return "vulnerable"
    else:
        return "critical"


def apply_turnout_simulation(
    scores: Dict,
    turnout_change_pct: float,
) -> Dict:
    """
    What-if simulation: adjust mobilization scores by a turnout change.
    Returns comparison data: original vs simulated.
    """
    comparison: List[Dict] = []

    for area in scores["area_scores"]:
        original_mob = area.get("mobilization_score")
        original_phi = area.get("political_health_index")

        if original_mob is not None:
            new_mob = min(100, max(0, original_mob + turnout_change_pct))
        else:
            new_mob = None

        # Recalculate PHI with new mobilization
        simulated = dict(area)
        simulated["mobilization_score"] = new_mob
        new_phi = _compute_phi(simulated, scores["available_scores"])

        comparison.append({
            "area_name": area["area_name"],
            "original_phi": original_phi,
            "simulated_phi": new_phi,
            "phi_change": round((new_phi or 0) - (original_phi or 0), 1),
            "original_mobilization": original_mob,
            "simulated_mobilization": new_mob,
            "health_label_original": _classify_health(original_phi),
            "health_label_simulated": _classify_health(new_phi),
        })

    comparison.sort(key=lambda x: abs(x["phi_change"]), reverse=True)

    return {
        "turnout_change_pct": turnout_change_pct,
        "comparison": comparison,
        "areas_improved": sum(1 for c in comparison if c["phi_change"] > 0),
        "areas_declined": sum(1 for c in comparison if c["phi_change"] < 0),
        "avg_phi_change": round(
            np.mean([c["phi_change"] for c in comparison]), 1
        ),
    }
