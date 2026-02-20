"""
Strategic Pattern Engine
Rule-based + AI hybrid detection of political risks,
opportunities, and strategic priorities.
"""

from typing import Dict, List, Any, Optional

# ======================== PATTERN DEFINITIONS ========================

STRATEGIC_PATTERNS = [
    # RISKS
    {
        "id": "support_erosion",
        "name": "Support Erosion Risk",
        "type": "risk",
        "severity": "critical",
        "conditions": {"support_score": ("<", 35), "sentiment_score": ("<", 40)},
        "description": "Low electoral support coupled with negative voter sentiment signals active support erosion.",
        "recommendation": "Deploy senior leadership for crisis intervention. Hold open forums, address grievances immediately.",
        "icon": "🔴",
    },
    {
        "id": "mobilization_gap",
        "name": "Mobilization Gap",
        "type": "risk",
        "severity": "high",
        "conditions": {"support_score": (">", 50), "mobilization_score": ("<", 35)},
        "description": "Strong support base but weak ground mobilization — votes at risk of not materializing on election day.",
        "recommendation": "Activate booth-level management. Intensify door-to-door campaigns and engage local influencers.",
        "icon": "🟠",
    },
    {
        "id": "retention_risk",
        "name": "Retention Risk",
        "type": "risk",
        "severity": "high",
        "conditions": {"support_score": (">", 45), "sentiment_score": ("<", 35)},
        "description": "Past electoral support exists but current sentiment is declining — voter loyalty at risk.",
        "recommendation": "Targeted outreach to disenchanted supporters. Acknowledge concerns and communicate concrete plans.",
        "icon": "🟠",
    },
    {
        "id": "organizational_weakness",
        "name": "Organizational Weakness",
        "type": "risk",
        "severity": "medium",
        "conditions": {"org_strength_score": ("<", 30)},
        "description": "Weak party organization — insufficient volunteers, booth agents, or cadre strength.",
        "recommendation": "Recruit local volunteers, establish ward-level committees, train booth agents.",
        "icon": "🟡",
    },
    {
        "id": "funding_shortfall",
        "name": "Funding Shortfall",
        "type": "risk",
        "severity": "medium",
        "conditions": {"finance_score": ("<", 30)},
        "description": "Insufficient campaign funding compared to other areas — limits outreach capacity.",
        "recommendation": "Prioritize donor outreach, optimize spending, redirect surplus from well-funded zones.",
        "icon": "🟡",
    },
    {
        "id": "sentiment_decline",
        "name": "Sentiment Decline",
        "type": "risk",
        "severity": "medium",
        "conditions": {"sentiment_score": ("<", 30)},
        "description": "Strongly negative voter sentiment — public dissatisfaction is high.",
        "recommendation": "Launch grievance redressal campaigns. Address top voter concerns through policy communication.",
        "icon": "🟡",
    },
    # OPPORTUNITIES
    {
        "id": "untapped_potential",
        "name": "Untapped Opportunity Zone",
        "type": "opportunity",
        "severity": "high",
        "conditions": {"support_score": ("<", 40), "sentiment_score": (">", 55)},
        "description": "Low current support but positive sentiment — voters are receptive but not yet captured.",
        "recommendation": "Increase visibility: candidate visits, local events, targeted digital campaigns.",
        "icon": "🟢",
    },
    {
        "id": "momentum_zone",
        "name": "Momentum Zone",
        "type": "opportunity",
        "severity": "high",
        "conditions": {"support_score": (">", 55), "mobilization_score": (">", 55), "sentiment_score": (">", 50)},
        "description": "Strong across all fronts — this zone has momentum. Capitalize to maximize margin.",
        "recommendation": "Leverage for rally venues, media events. Use as model for other areas.",
        "icon": "🟢",
    },
    {
        "id": "swing_convertible",
        "name": "Swing Convertible",
        "type": "opportunity",
        "severity": "medium",
        "conditions": {"support_score": (">", 35), "support_score_max": ("<", 55), "sentiment_score": (">", 45)},
        "description": "Competitive zone with positive leanings — small effort could flip this area.",
        "recommendation": "Focus door-to-door canvassing. Deploy persuasion teams with targeted messaging.",
        "icon": "🔵",
    },
    {
        "id": "digital_opportunity",
        "name": "Digital Campaign Opportunity",
        "type": "opportunity",
        "severity": "medium",
        "conditions": {"mobilization_score": ("<", 40), "sentiment_score": (">", 50)},
        "description": "Low physical mobilization but positive sentiment — digital channels can bridge the gap.",
        "recommendation": "Deploy social media campaigns, WhatsApp groups, and digital voter engagement tools.",
        "icon": "🔵",
    },
]


def detect_patterns(area_scores: List[Dict]) -> Dict[str, Any]:
    """
    Run all strategic patterns against each area's scores.
    Returns tagged risks, opportunities, and priority rankings.
    """
    all_risks: List[Dict] = []
    all_opportunities: List[Dict] = []
    area_tags: Dict[str, Dict] = {}

    for area in area_scores:
        area_name = area["area_name"]
        risks: List[Dict] = []
        opportunities: List[Dict] = []

        for pattern in STRATEGIC_PATTERNS:
            if _check_conditions(area, pattern["conditions"]):
                tag = {
                    "pattern_id": pattern["id"],
                    "name": pattern["name"],
                    "severity": pattern["severity"],
                    "description": pattern["description"],
                    "recommendation": pattern["recommendation"],
                    "icon": pattern["icon"],
                    "area_name": area_name,
                }
                if pattern["type"] == "risk":
                    risks.append(tag)
                    all_risks.append(tag)
                else:
                    opportunities.append(tag)
                    all_opportunities.append(tag)

        # Compute priority level
        critical_count = sum(1 for r in risks if r["severity"] == "critical")
        high_count = sum(1 for r in risks if r["severity"] == "high")
        if critical_count > 0:
            priority = "critical"
        elif high_count > 0:
            priority = "high"
        elif len(risks) > 0:
            priority = "medium"
        else:
            priority = "low"

        area_tags[area_name] = {
            "risk_tags": risks,
            "opportunity_tags": opportunities,
            "priority_level": priority,
            "risk_count": len(risks),
            "opportunity_count": len(opportunities),
        }

    # Sort risks by severity
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    all_risks.sort(key=lambda x: severity_order.get(x["severity"], 9))
    all_opportunities.sort(key=lambda x: severity_order.get(x["severity"], 9))

    # Opportunity-Effort matrix
    matrix = _build_opportunity_matrix(area_scores)

    return {
        "area_tags": area_tags,
        "all_risks": all_risks,
        "all_opportunities": all_opportunities,
        "opportunity_matrix": matrix,
        "total_risks": len(all_risks),
        "total_opportunities": len(all_opportunities),
    }


def _check_conditions(area: Dict, conditions: Dict) -> bool:
    """Evaluate pattern conditions against area scores."""
    for key, (op, threshold) in conditions.items():
        # Handle special key suffix "_max" for range checks
        actual_key = key.replace("_max", "")
        score = area.get(actual_key)
        if score is None:
            return False

        if op == "<" and not (score < threshold):
            return False
        elif op == ">" and not (score > threshold):
            return False
        elif op == "<=" and not (score <= threshold):
            return False
        elif op == ">=" and not (score >= threshold):
            return False

    return True


def _build_opportunity_matrix(area_scores: List[Dict]) -> List[Dict]:
    """
    Build opportunity-effort matrix data for scatter plot.
    X = Effort Required (100 - resource scores)
    Y = Gain Potential (100 - support score, weighted by sentiment)
    """
    matrix: List[Dict] = []

    for area in area_scores:
        # Effort: how hard to make change (low resources = high effort)
        resource_scores = []
        for key in ["org_strength_score", "finance_score", "mobilization_score"]:
            val = area.get(key)
            if val is not None:
                resource_scores.append(val)
        effort = 100 - (sum(resource_scores) / len(resource_scores)) if resource_scores else 50

        # Gain: room to grow (low support = more room), boosted by positive sentiment
        support = area.get("support_score", 50) or 50
        sentiment = area.get("sentiment_score", 50) or 50
        gain = (100 - support) * (sentiment / 100 + 0.5)
        gain = min(100, max(0, gain))

        phi = area.get("political_health_index", 50) or 50

        # Quadrant classification
        if gain > 50 and effort < 50:
            quadrant = "Quick Wins"
        elif gain > 50 and effort >= 50:
            quadrant = "Strategic Investments"
        elif gain <= 50 and effort < 50:
            quadrant = "Maintain & Protect"
        else:
            quadrant = "Deprioritize"

        matrix.append({
            "area_name": area["area_name"],
            "effort_required": round(effort, 1),
            "gain_potential": round(gain, 1),
            "phi": round(phi, 1),
            "quadrant": quadrant,
            "health_label": area.get("health_label", "unknown"),
        })

    return matrix
