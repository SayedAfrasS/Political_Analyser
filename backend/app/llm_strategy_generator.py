"""
LLM Strategy Generator
Generates strategic recommendations using Groq Cloud API.
Supports scenario modes and rule-based fallback.
"""

import os
import json
import httpx
from typing import Dict, Any, List, Optional

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

SCENARIO_DESCRIPTIONS = {
    "balanced": "Balanced approach — optimize across all dimensions for overall political health.",
    "defensive": "DEFENSIVE strategy — prioritize protecting existing strongholds and preventing any support erosion in core areas.",
    "expansion": "EXPANSION strategy — focus resources on capturing new territories, converting swing zones, and untapped opportunity areas.",
    "swing": "SWING CONSOLIDATION — concentrate on battleground zones where small shifts in turnout or sentiment can flip outcomes.",
}


def generate_strategy(
    scores: Dict,
    patterns: Dict,
    column_mapping: Dict,
    metadata: Dict,
    scenario: str = "balanced",
) -> Dict[str, Any]:
    """Generate strategic recommendations. Uses LLM when available."""
    api_key = os.getenv("GROQ_API_KEY", "")

    if api_key and api_key not in ("", "your_groq_api_key_here"):
        prompt = _build_prompt(scores, patterns, metadata, scenario)
        result = _call_groq(api_key, prompt)
        if result:
            result["source"] = "groq_ai"
            result["scenario"] = scenario
            return result

    result = _generate_rule_based(scores, patterns, scenario)
    result["source"] = "rule_based"
    result["scenario"] = scenario
    return result


# ======================== LLM GENERATION ========================

def _build_prompt(scores: Dict, patterns: Dict, metadata: Dict, scenario: str) -> str:
    """Build comprehensive strategy prompt."""
    scenario_desc = SCENARIO_DESCRIPTIONS.get(scenario, SCENARIO_DESCRIPTIONS["balanced"])

    # Area scores summary
    area_lines = []
    for area in scores.get("area_scores", [])[:20]:
        parts = [f"  {area['area_name']}: PHI={area.get('political_health_index', 'N/A')} ({area.get('health_label', '?')})"]
        for key in ["support_score", "sentiment_score", "mobilization_score", "org_strength_score", "finance_score"]:
            val = area.get(key)
            if val is not None:
                parts.append(f"{key.replace('_score', '')}={val}")
        area_lines.append(", ".join(parts))

    areas_text = "\n".join(area_lines)

    # Risks
    risk_lines = []
    for r in patterns.get("all_risks", [])[:15]:
        risk_lines.append(f"  [{r['severity'].upper()}] {r['area_name']}: {r['name']} — {r['description']}")
    risks_text = "\n".join(risk_lines) if risk_lines else "  No major risks detected."

    # Opportunities
    opp_lines = []
    for o in patterns.get("all_opportunities", [])[:10]:
        opp_lines.append(f"  [{o['severity'].upper()}] {o['area_name']}: {o['name']} — {o['description']}")
    opps_text = "\n".join(opp_lines) if opp_lines else "  No clear opportunities detected."

    prompt = f"""You are a senior political analyst providing deep strategic analysis.
Analyze the intelligence data below and generate actionable campaign strategy.

SCENARIO: {scenario_desc}

DATASET: {metadata.get('filename', 'Political Dataset')} — {metadata.get('row_count', 0)} records, {metadata.get('column_count', 0)} columns

POLITICAL HEALTH BY ZONE:
{areas_text}

RISK ALERTS:
{risks_text}

OPPORTUNITY ZONES:
{opps_text}

AVAILABLE SCORE DIMENSIONS: {', '.join(scores.get('available_scores', []))}
WARNINGS: {'; '.join(scores.get('warnings', [])) or 'None'}

Based ONLY on the data above, generate strategic recommendations.
Use political language, not statistical jargon.

Return ONLY valid JSON:
{{
    "executive_summary": "2-3 sentence high-level strategic assessment",
    "overall_health_assessment": "One-line health rating of the campaign",
    "risk_analysis": [
        {{"zone": "area_name", "risk": "description", "severity": "critical|high|medium|low", "immediate_action": "specific action"}}
    ],
    "opportunity_analysis": [
        {{"zone": "area_name", "opportunity": "description", "potential": "high|medium|low", "action": "specific action"}}
    ],
    "tactical_recommendations": [
        {{"title": "recommendation title", "description": "detailed action", "priority": "immediate|high|medium|low", "target_zones": ["zone1"], "expected_impact": "impact description"}}
    ],
    "resource_allocation": [
        {{"zone": "area_name", "recommended_focus": "what to focus on", "resource_priority": "high|medium|low"}}
    ],
    "messaging_strategy": [
        {{"target_audience": "audience segment", "key_message": "message", "channel": "channel"}}
    ]
}}

Generate 3-5 items per category. Be specific and data-driven."""

    return prompt


def _call_groq(api_key: str, prompt: str) -> Optional[Dict]:
    """Call Groq API and parse response."""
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
                "temperature": 0.7,
                "max_tokens": 3500,
            },
            timeout=45.0,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"].strip()

        if content.startswith("```"):
            lines = content.split("\n")
            end = len(lines) - 1
            for i in range(len(lines) - 1, 0, -1):
                if lines[i].strip() == "```":
                    end = i
                    break
            content = "\n".join(lines[1:end]).strip()

        result = json.loads(content)
        print("  ✅ LLM strategy generated successfully")
        return result

    except Exception as e:
        print(f"  ⚠️ LLM strategy generation failed: {e}")
        return None


# ======================== RULE-BASED FALLBACK ========================

def _generate_rule_based(scores: Dict, patterns: Dict, scenario: str) -> Dict:
    """Comprehensive rule-based strategy generation."""
    area_scores = scores.get("area_scores", [])

    # Executive summary
    total = len(area_scores)
    strongholds = [a for a in area_scores if a.get("health_label") == "stronghold"]
    critical = [a for a in area_scores if a.get("health_label") in ("critical", "vulnerable")]
    competitive = [a for a in area_scores if a.get("health_label") == "competitive"]

    exec_summary = (
        f"Campaign analysis covers {total} zones. "
        f"{len(strongholds)} are strongholds, {len(competitive)} are competitive battlegrounds, "
        f"and {len(critical)} require urgent attention. "
    )

    if scenario == "defensive":
        exec_summary += "Defensive posture recommended — protect the base before expanding."
    elif scenario == "expansion":
        exec_summary += "Expansion opportunities exist in competitive and untapped zones."
    elif scenario == "swing":
        exec_summary += "Focus resources on swing zones where margins are thin."
    else:
        exec_summary += "A balanced approach with targeted interventions is recommended."

    # Risk analysis
    risk_analysis = []
    for r in patterns.get("all_risks", [])[:5]:
        risk_analysis.append({
            "zone": r["area_name"],
            "risk": r["description"],
            "severity": r["severity"],
            "immediate_action": r["recommendation"],
        })

    # Opportunity analysis
    opp_analysis = []
    for o in patterns.get("all_opportunities", [])[:5]:
        opp_analysis.append({
            "zone": o["area_name"],
            "opportunity": o["description"],
            "potential": o["severity"],
            "action": o["recommendation"],
        })

    # Tactical recommendations
    tactical: List[Dict] = []
    if critical:
        tactical.append({
            "title": "Crisis Intervention in Vulnerable Zones",
            "description": f"Deploy senior leadership to {', '.join(a['area_name'] for a in critical[:3])} for damage control.",
            "priority": "immediate",
            "target_zones": [a["area_name"] for a in critical[:3]],
            "expected_impact": "Prevent further support erosion and stabilize voter sentiment.",
        })

    low_mob = [a for a in area_scores if (a.get("mobilization_score") or 100) < 35]
    if low_mob:
        tactical.append({
            "title": "Ground Game Activation",
            "description": f"Mobilization gaps in {', '.join(a['area_name'] for a in low_mob[:3])}: activate booth-level teams.",
            "priority": "high",
            "target_zones": [a["area_name"] for a in low_mob[:3]],
            "expected_impact": "Convert existing support into actual votes through direct voter contact.",
        })

    if strongholds:
        tactical.append({
            "title": "Leverage Stronghold Momentum",
            "description": f"Use {', '.join(a['area_name'] for a in strongholds[:2])} as rally venues and success stories.",
            "priority": "medium",
            "target_zones": [a["area_name"] for a in strongholds[:2]],
            "expected_impact": "Generate positive media coverage and boost volunteer morale.",
        })

    tactical.append({
        "title": "Digital Campaign Blitz",
        "description": "Launch targeted social media campaigns in zones with low mobilization but positive sentiment.",
        "priority": "high",
        "target_zones": [a["area_name"] for a in area_scores if (a.get("mobilization_score") or 100) < 40][:4],
        "expected_impact": "Reach voters who are receptive but not yet contacted through traditional channels.",
    })

    # Resource allocation
    resource = []
    for area in area_scores[:8]:
        phi = area.get("political_health_index", 50)
        if phi and phi < 35:
            focus = "Crisis management and grievance redressal"
            priority = "high"
        elif phi and phi < 55:
            focus = "Targeted outreach and persuasion"
            priority = "high" if scenario == "swing" else "medium"
        elif phi and phi >= 75:
            focus = "Voter turnout and momentum protection"
            priority = "high" if scenario == "defensive" else "medium"
        else:
            focus = "Balanced engagement"
            priority = "medium"

        resource.append({
            "zone": area["area_name"],
            "recommended_focus": focus,
            "resource_priority": priority,
        })

    # Messaging
    messaging = [
        {
            "target_audience": "Disillusioned supporters",
            "key_message": "We heard you. Here's what we're doing differently.",
            "channel": "Door-to-door, WhatsApp groups",
        },
        {
            "target_audience": "Youth voters",
            "key_message": "Your future, your voice — jobs, education, opportunity.",
            "channel": "Instagram, YouTube, Campus events",
        },
        {
            "target_audience": "Swing voters",
            "key_message": "Compare our track record — development that you can see.",
            "channel": "Local media, pamphlets, community meetings",
        },
    ]

    return {
        "executive_summary": exec_summary,
        "overall_health_assessment": f"{len(strongholds)}/{total} zones healthy, {len(critical)}/{total} need intervention",
        "risk_analysis": risk_analysis,
        "opportunity_analysis": opp_analysis,
        "tactical_recommendations": tactical,
        "resource_allocation": resource,
        "messaging_strategy": messaging,
    }
