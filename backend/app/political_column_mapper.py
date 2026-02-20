"""
Political Column Mapper
Uses LLM to classify each dataset column into political meaning categories.
Falls back to keyword heuristics when LLM is unavailable.
"""

import os
import json
import httpx
from typing import Dict, List, Optional

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

POLITICAL_CATEGORIES = [
    "ELECTORAL_PERFORMANCE",
    "VOTER_SENTIMENT",
    "OUTREACH_MOBILIZATION",
    "FUNDRAISING",
    "ORGANIZATIONAL_STRENGTH",
    "DEMOGRAPHICS",
    "GEOGRAPHIC_IDENTIFIER",
    "UNKNOWN",
]

CATEGORY_DISPLAY = {
    "ELECTORAL_PERFORMANCE": "Electoral Performance",
    "VOTER_SENTIMENT": "Voter Sentiment",
    "OUTREACH_MOBILIZATION": "Outreach & Mobilization",
    "FUNDRAISING": "Fundraising",
    "ORGANIZATIONAL_STRENGTH": "Organizational Strength",
    "DEMOGRAPHICS": "Demographics",
    "GEOGRAPHIC_IDENTIFIER": "Geographic Identifier",
    "UNKNOWN": "Unknown",
}


def map_columns(columns_metadata: List[Dict]) -> Dict[str, Dict]:
    """
    Classify each column into a political category.
    Uses LLM when available, falls back to keyword heuristics.
    Returns: {column_name: {category, confidence, reasoning, source}}
    """
    api_key = os.getenv("GROQ_API_KEY", "")
    if api_key and api_key not in ("", "your_groq_api_key_here"):
        result = _map_with_llm(api_key, columns_metadata)
        if result:
            print("  ✅ LLM column mapping complete")
            return result

    print("  📋 Using heuristic column mapping")
    return _map_with_heuristics(columns_metadata)


def group_columns_by_category(mapping: Dict[str, Dict]) -> Dict[str, List[str]]:
    """Group column names by political category."""
    groups: Dict[str, List[str]] = {cat: [] for cat in POLITICAL_CATEGORIES}
    for col_name, info in mapping.items():
        groups[info["category"]].append(col_name)
    return groups


# ======================== LLM MAPPING ========================

def _map_with_llm(api_key: str, columns_metadata: List[Dict]) -> Optional[Dict]:
    """Classify columns using Groq LLM."""
    col_lines = []
    for col in columns_metadata:
        samples = ", ".join(str(s) for s in col["sample_values"][:3])
        col_lines.append(f'  "{col["name"]}": dtype={col["dtype"]}, unique={col["unique_count"]}, samples=[{samples}]')

    columns_text = "\n".join(col_lines)

    prompt = f"""You are a political data analyst. Classify each dataset column into EXACTLY ONE political category.

Categories:
1. ELECTORAL_PERFORMANCE — Vote counts, vote shares, margins, past election results, winning/losing data
2. VOTER_SENTIMENT — Satisfaction scores, feedback text, survey responses, approval ratings, complaints
3. OUTREACH_MOBILIZATION — Campaign visits, rallies, digital reach, phone calls, turnout percentages, door-to-door data
4. FUNDRAISING — Funds collected, expenditure, donations, financial amounts
5. ORGANIZATIONAL_STRENGTH — Volunteers, booth agents, party workers, meetings held, cadre strength
6. DEMOGRAPHICS — Age groups, literacy rates, gender ratios, population stats, education levels
7. GEOGRAPHIC_IDENTIFIER — Booth IDs, ward names, constituency names, area names, location codes
8. UNKNOWN — Cannot determine political relevance

Dataset columns:
{columns_text}

Return ONLY valid JSON (no markdown, no explanation):
{{
  "classifications": {{
    "column_name": {{"category": "CATEGORY_NAME", "confidence": 0.9, "reasoning": "brief reason"}}
  }}
}}"""

    try:
        response = httpx.post(
            GROQ_API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
                "max_tokens": 2000,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"].strip()

        # Strip markdown code fences if present
        if content.startswith("```"):
            lines = content.split("\n")
            end = len(lines) - 1
            for i in range(len(lines) - 1, 0, -1):
                if lines[i].strip() == "```":
                    end = i
                    break
            content = "\n".join(lines[1:end])

        data = json.loads(content)
        classifications = data.get("classifications", {})

        result: Dict[str, Dict] = {}
        for col_name, info in classifications.items():
            cat = info.get("category", "UNKNOWN")
            if cat not in POLITICAL_CATEGORIES:
                cat = "UNKNOWN"
            result[col_name] = {
                "category": cat,
                "display_category": CATEGORY_DISPLAY.get(cat, cat),
                "confidence": round(float(info.get("confidence", 0.5)), 2),
                "reasoning": str(info.get("reasoning", "")),
                "source": "llm",
            }

        # Ensure all columns from metadata are covered
        col_names = {c["name"] for c in columns_metadata}
        for name in col_names:
            if name not in result:
                result[name] = {
                    "category": "UNKNOWN",
                    "display_category": "Unknown",
                    "confidence": 0.3,
                    "reasoning": "Not classified by LLM",
                    "source": "llm",
                }

        return result

    except Exception as e:
        print(f"  ⚠️ LLM column mapping failed: {e}")
        return None


# ======================== HEURISTIC FALLBACK ========================

_KEYWORD_MAP = {
    "GEOGRAPHIC_IDENTIFIER": [
        "booth", "ward", "constituency", "district", "area", "zone",
        "region", "block", "state", "location", "_id", "name",
    ],
    "ELECTORAL_PERFORMANCE": [
        "vote", "ballot", "elect", "margin", "swing", "party",
        "candidate", "winner", "loser", "prev_vote", "total_voter",
    ],
    "VOTER_SENTIMENT": [
        "sentiment", "satisfaction", "feedback", "opinion", "rating",
        "complaint", "approval", "survey", "report", "comment", "score",
    ],
    "OUTREACH_MOBILIZATION": [
        "outreach", "rally", "visit", "campaign", "digital", "phone",
        "door", "turnout", "mobiliz", "impression", "call", "reach",
    ],
    "FUNDRAISING": [
        "fund", "donat", "expenditure", "spend", "financ", "budget",
        "amount", "money", "collection", "cost",
    ],
    "ORGANIZATIONAL_STRENGTH": [
        "volunteer", "agent", "worker", "cadre", "meeting", "organiz",
        "member", "committee", "booth_agent", "activist",
    ],
    "DEMOGRAPHICS": [
        "age", "gender", "literacy", "education", "population", "youth",
        "income", "demographic", "male", "female",
    ],
}


def _map_with_heuristics(columns_metadata: List[Dict]) -> Dict[str, Dict]:
    """Classify columns using keyword matching."""
    result: Dict[str, Dict] = {}

    for col in columns_metadata:
        name_lower = col["name"].lower()
        matched_cat = "UNKNOWN"

        for category, keywords in _KEYWORD_MAP.items():
            if any(kw in name_lower for kw in keywords):
                matched_cat = category
                break

        # Text columns with long values → likely sentiment
        if matched_cat == "UNKNOWN" and col["dtype"] == "object":
            avg_len = sum(len(str(s)) for s in col["sample_values"]) / max(len(col["sample_values"]), 1)
            if avg_len > 30:
                matched_cat = "VOTER_SENTIMENT"

        result[col["name"]] = {
            "category": matched_cat,
            "display_category": CATEGORY_DISPLAY.get(matched_cat, matched_cat),
            "confidence": 0.7 if matched_cat != "UNKNOWN" else 0.3,
            "reasoning": "keyword heuristic",
            "source": "heuristic",
        }

    return result
