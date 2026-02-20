"""
Report Generator — Political Analyser
Produces stunning, executive-grade PDF and PPT reports
with deep analysis charts, metric explanations, and professional branding.
"""

import io
import math
from datetime import datetime
from typing import Dict, Any, List

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage, KeepTogether, HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# ======================== BRAND CONSTANTS ========================

# PDF colors
NAVY = colors.Color(0.06, 0.10, 0.22)
BRAND_BLUE = colors.Color(0.15, 0.38, 0.85)
ACCENT_CYAN = colors.Color(0.22, 0.72, 0.87)
LIGHT_BG = colors.Color(0.96, 0.97, 0.98)
DARK_BG = colors.Color(0.06, 0.10, 0.22)
WHITE = colors.white
DIVIDER = colors.Color(0.82, 0.85, 0.90)

# PPT colors
PPT_NAVY = RGBColor(255, 255, 255)
PPT_BLUE = RGBColor(37, 99, 235)
PPT_CYAN = RGBColor(14, 116, 144)
PPT_GREEN = RGBColor(22, 163, 74)
PPT_RED = RGBColor(220, 38, 38)
PPT_AMBER = RGBColor(217, 119, 6)
PPT_WHITE = RGBColor(255, 255, 255)
PPT_DARK = RGBColor(30, 41, 59)
PPT_GRAY = RGBColor(100, 116, 139)
PPT_LIGHT = RGBColor(241, 245, 249)
PPT_BORDER = RGBColor(226, 232, 240)

HEALTH_COLORS_HEX = {
    "stronghold": "#22c55e",
    "favorable": "#4ade80",
    "competitive": "#eab308",
    "vulnerable": "#f97316",
    "critical": "#ef4444",
    "unknown": "#94a3b8",
}

HEALTH_COLORS_RGB = {
    "stronghold": RGBColor(34, 197, 94),
    "favorable": RGBColor(74, 222, 128),
    "competitive": RGBColor(234, 179, 8),
    "vulnerable": RGBColor(249, 115, 22),
    "critical": RGBColor(239, 68, 68),
    "unknown": RGBColor(148, 163, 184),
}

HEALTH_COLORS = HEALTH_COLORS_HEX  # backward compat alias

DIM_LABELS = {
    "support_score": "Support Strength",
    "sentiment_score": "Voter Sentiment",
    "mobilization_score": "Mobilization Reach",
    "org_strength_score": "Organizational Strength",
    "finance_score": "Financial Health",
}

DIM_EXPLANATIONS = {
    "support_score": "Measures electoral vote share and trends — how many people vote for you vs opponents.",
    "sentiment_score": "Captures public mood from feedback, ratings, and field notes using AI sentiment analysis.",
    "mobilization_score": "Reflects ground-level campaign activity — door visits, rallies, turnout, digital outreach.",
    "org_strength_score": "Measures party machinery health — active volunteers, booth agents, committee presence.",
    "finance_score": "Tracks fundraising vs expenditure balance — well-funded zones sustain longer campaign pushes.",
}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "axes.spines.top": False,
    "axes.spines.right": False,
})


# ======================== CHART HELPERS ========================

def _styled_radar(area: Dict, available_scores: List[str], dark_bg: bool = False) -> io.BytesIO:
    """Premium radar chart with gradient fill."""
    labels = [DIM_LABELS.get(k, k) for k in available_scores if area.get(k) is not None]
    values = [area.get(k) for k in available_scores if area.get(k) is not None]

    if not values:
        return _empty_chart("No dimension data available")

    n = len(labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    values_p = values + [values[0]]
    angles_p = angles + [angles[0]]

    bg = "#0f1937" if dark_bg else "#ffffff"
    fg = "#e2e8f0" if dark_bg else "#1e293b"
    grid_c = "#334155" if dark_bg else "#cbd5e1"

    fig, ax = plt.subplots(figsize=(5.5, 5.5), subplot_kw=dict(polar=True), facecolor=bg)
    ax.set_facecolor(bg)

    ax.fill(angles_p, values_p, alpha=0.20, color="#3b82f6")
    ax.fill(angles_p, values_p, alpha=0.08, color="#38bdf8")
    ax.plot(angles_p, values_p, "o-", color="#3b82f6", linewidth=2.5, markersize=7,
            markerfacecolor="#38bdf8", markeredgecolor="#ffffff", markeredgewidth=1.5)

    ax.set_xticks(angles)
    ax.set_xticklabels(labels, fontsize=9, fontweight="bold", color=fg)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100])
    ax.set_yticklabels(["25", "50", "75", "100"], fontsize=7, color=grid_c)
    ax.yaxis.grid(True, color=grid_c, linestyle="--", alpha=0.5)
    ax.xaxis.grid(True, color=grid_c, linestyle="--", alpha=0.3)

    phi = area.get("political_health_index")
    label = area.get("health_label", "").title()
    title_text = f"{area['area_name']}"
    sub_text = f"PHI: {phi:.1f} · {label}" if phi else ""
    ax.set_title(title_text, fontsize=14, fontweight="bold", color=fg, pad=25)
    if sub_text:
        ax.text(0.5, 1.02, sub_text, fontsize=10, color="#64748b",
                ha="center", transform=ax.transAxes)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor=bg)
    plt.close(fig)
    buf.seek(0)
    return buf


def _health_ranking_chart(area_scores: List[Dict], dark_bg: bool = False) -> io.BytesIO:
    """Horizontal gradient bar chart of PHI by area."""
    areas = [a["area_name"][:20] for a in area_scores[:15]]
    phis = [a.get("political_health_index", 0) or 0 for a in area_scores[:15]]
    bar_colors = [HEALTH_COLORS_HEX.get(a.get("health_label", "unknown"), "#94a3b8") for a in area_scores[:15]]

    bg = "#0f1937" if dark_bg else "#ffffff"
    fg = "#e2e8f0" if dark_bg else "#1e293b"
    grid_c = "#334155" if dark_bg else "#e2e8f0"

    fig, ax = plt.subplots(figsize=(9, max(3.5, len(areas) * 0.45)), facecolor=bg)
    ax.set_facecolor(bg)

    bars = ax.barh(areas, phis, color=bar_colors, edgecolor="none", height=0.65, zorder=3)
    ax.set_xlim(0, 110)
    ax.invert_yaxis()
    ax.tick_params(axis="y", labelsize=10, colors=fg)
    ax.tick_params(axis="x", labelsize=9, colors="#64748b")
    ax.xaxis.grid(True, color=grid_c, linestyle="--", alpha=0.4, zorder=0)

    for bar, phi in zip(bars, phis):
        ax.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                f"{phi:.0f}", va="center", fontsize=10, fontweight="bold", color=fg)

    ax.set_xlabel("Political Health Index (0–100)", fontsize=10, color="#64748b", labelpad=10)
    ax.set_title("Zone Health Rankings", fontsize=15, fontweight="bold", color=fg, pad=15)

    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor=bg)
    plt.close(fig)
    buf.seek(0)
    return buf


def _dimension_comparison_chart(area_scores: List[Dict], available_scores: List[str]) -> io.BytesIO:
    """Grouped bar chart comparing dimension scores across top zones."""
    top = area_scores[:8]
    names = [a["area_name"][:14] for a in top]
    dims_avail = [k for k in available_scores if any(a.get(k) is not None for a in top)]

    if not dims_avail:
        return _empty_chart("No dimension data")

    x = np.arange(len(names))
    width = 0.8 / len(dims_avail)
    dim_colors = ["#3b82f6", "#22c55e", "#f59e0b", "#8b5cf6", "#ef4444"]

    fig, ax = plt.subplots(figsize=(10, 5), facecolor="#ffffff")
    ax.set_facecolor("#ffffff")

    for i, dk in enumerate(dims_avail):
        vals = [a.get(dk) or 0 for a in top]
        offset = (i - len(dims_avail) / 2 + 0.5) * width
        ax.bar(x + offset, vals, width * 0.9, label=DIM_LABELS.get(dk, dk),
               color=dim_colors[i % len(dim_colors)], edgecolor="none", zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=9, rotation=15, ha="right")
    ax.set_ylabel("Score (0–100)", fontsize=10, color="#64748b")
    ax.set_ylim(0, 110)
    ax.set_title("Dimension Score Comparison by Zone", fontsize=14, fontweight="bold", color="#1e293b", pad=15)
    ax.legend(fontsize=8, loc="upper right", framealpha=0.9, edgecolor="#e2e8f0")
    ax.yaxis.grid(True, color="#e2e8f0", linestyle="--", alpha=0.6, zorder=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def _health_distribution_pie(area_scores: List[Dict]) -> io.BytesIO:
    """Donut chart of health label distribution."""
    counts = {}
    for a in area_scores:
        lbl = a.get("health_label", "unknown")
        counts[lbl] = counts.get(lbl, 0) + 1

    if not counts:
        return _empty_chart("No data")

    labels = list(counts.keys())
    sizes = list(counts.values())
    pie_colors = [HEALTH_COLORS_HEX.get(l, "#94a3b8") for l in labels]

    fig, ax = plt.subplots(figsize=(5, 5), facecolor="#ffffff")
    wedges, texts, autotexts = ax.pie(
        sizes, labels=[f"{l.title()} ({c})" for l, c in zip(labels, sizes)],
        colors=pie_colors, autopct="%1.0f%%", startangle=90,
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
        textprops=dict(fontsize=10, color="#1e293b"),
        pctdistance=0.78,
    )
    for at in autotexts:
        at.set_fontweight("bold")
        at.set_fontsize(9)
        at.set_color("#ffffff")

    ax.set_title("Zone Health Distribution", fontsize=14, fontweight="bold", color="#1e293b", pad=15)
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def _opportunity_matrix_chart(matrix: List[Dict]) -> io.BytesIO:
    """Professional scatter plot: Effort vs Gain with labeled quadrants."""
    fig, ax = plt.subplots(figsize=(8, 5.5), facecolor="#ffffff")
    ax.set_facecolor("#fafbfc")

    qcolors = {
        "Quick Wins": "#22c55e",
        "Strategic Investments": "#3b82f6",
        "Maintain & Protect": "#eab308",
        "Deprioritize": "#94a3b8",
    }

    # Quadrant shading
    ax.fill_between([0, 50], 50, 100, alpha=0.06, color="#22c55e")
    ax.fill_between([50, 100], 50, 100, alpha=0.06, color="#3b82f6")
    ax.fill_between([0, 50], 0, 50, alpha=0.04, color="#eab308")
    ax.fill_between([50, 100], 0, 50, alpha=0.04, color="#94a3b8")

    for item in matrix:
        c = qcolors.get(item["quadrant"], "#94a3b8")
        ax.scatter(item["effort_required"], item["gain_potential"],
                   c=c, s=120, edgecolors="white", linewidth=1.5, zorder=5, alpha=0.9)
        ax.annotate(item["area_name"][:12],
                    (item["effort_required"], item["gain_potential"]),
                    fontsize=7.5, ha="center", va="bottom",
                    xytext=(0, 6), textcoords="offset points", color="#334155")

    ax.axhline(y=50, color="#94a3b8", linestyle="--", alpha=0.6, linewidth=1)
    ax.axvline(x=50, color="#94a3b8", linestyle="--", alpha=0.6, linewidth=1)

    ax.text(25, 92, "QUICK WINS", ha="center", fontsize=11, color="#16a34a", fontweight="bold", alpha=0.6)
    ax.text(75, 92, "STRATEGIC INVESTMENTS", ha="center", fontsize=11, color="#2563eb", fontweight="bold", alpha=0.6)
    ax.text(25, 5, "MAINTAIN & PROTECT", ha="center", fontsize=11, color="#ca8a04", fontweight="bold", alpha=0.6)
    ax.text(75, 5, "DEPRIORITIZE", ha="center", fontsize=11, color="#64748b", fontweight="bold", alpha=0.6)

    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Effort Required →", fontsize=11, color="#475569", labelpad=10)
    ax.set_ylabel("Gain Potential →", fontsize=11, color="#475569", labelpad=10)
    ax.set_title("Opportunity–Effort Matrix", fontsize=15, fontweight="bold", color="#1e293b", pad=15)
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def _dimension_avg_bars(area_scores: List[Dict], available_scores: List[str]) -> io.BytesIO:
    """Horizontal bar chart of average dimension scores with gradient coloring."""
    dims = []
    for k in available_scores:
        vals = [a.get(k) for a in area_scores if a.get(k) is not None]
        if vals:
            dims.append((DIM_LABELS.get(k, k), sum(vals) / len(vals)))

    if not dims:
        return _empty_chart("No dimension data")

    dims.sort(key=lambda x: x[1], reverse=True)
    labels = [d[0] for d in dims]
    values = [d[1] for d in dims]

    bar_colors = []
    for v in values:
        if v >= 65:
            bar_colors.append("#22c55e")
        elif v >= 45:
            bar_colors.append("#eab308")
        else:
            bar_colors.append("#ef4444")

    fig, ax = plt.subplots(figsize=(8, max(2.5, len(labels) * 0.7)), facecolor="#ffffff")
    ax.set_facecolor("#ffffff")

    bars = ax.barh(labels, values, color=bar_colors, edgecolor="none", height=0.55, zorder=3)
    ax.set_xlim(0, 110)
    ax.invert_yaxis()
    ax.tick_params(axis="y", labelsize=11, colors="#1e293b")

    for bar, v in zip(bars, values):
        ax.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                f"{v:.1f}", va="center", fontsize=11, fontweight="bold", color="#1e293b")

    ax.set_title("Average Score by Dimension", fontsize=14, fontweight="bold", color="#1e293b", pad=12)
    ax.xaxis.grid(True, color="#e2e8f0", linestyle="--", alpha=0.5, zorder=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf


def _empty_chart(msg: str) -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(4, 3), facecolor="#ffffff")
    ax.text(0.5, 0.5, msg, ha="center", va="center", fontsize=12, color="#94a3b8")
    ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, facecolor="#ffffff")
    plt.close(fig)
    buf.seek(0)
    return buf


# ======================== HELPER METRICS ========================

def _compute_report_metrics(scores: Dict, patterns: Dict) -> Dict:
    """Compute aggregate metrics for the report."""
    areas = scores.get("area_scores", [])
    total = len(areas)
    phis = [a.get("political_health_index") for a in areas]
    phis = [p for p in phis if p is not None]

    avg_phi = sum(phis) / len(phis) if phis else 0
    max_phi = max(phis) if phis else 0
    min_phi = min(phis) if phis else 0
    spread = max_phi - min_phi

    health_counts = {}
    for a in areas:
        lbl = a.get("health_label", "unknown")
        health_counts[lbl] = health_counts.get(lbl, 0) + 1

    strongholds = health_counts.get("stronghold", 0)
    critical = health_counts.get("critical", 0) + health_counts.get("vulnerable", 0)

    avail = scores.get("available_scores", [])
    dim_avgs = {}
    for k in avail:
        vals = [a.get(k) for a in areas if a.get(k) is not None]
        if vals:
            dim_avgs[k] = sum(vals) / len(vals)

    sorted_dims = sorted(dim_avgs.items(), key=lambda x: x[1], reverse=True)
    strongest = sorted_dims[0] if sorted_dims else None
    weakest = sorted_dims[-1] if sorted_dims else None

    risk_density = patterns.get("total_risks", 0) / total if total else 0
    quick_wins = len([m for m in patterns.get("opportunity_matrix", []) if m["quadrant"] == "Quick Wins"])

    return {
        "total_zones": total,
        "avg_phi": avg_phi,
        "max_phi": max_phi,
        "min_phi": min_phi,
        "spread": spread,
        "strongholds": strongholds,
        "critical": critical,
        "strongest": strongest,
        "weakest": weakest,
        "dim_avgs": dim_avgs,
        "risk_density": risk_density,
        "total_risks": patterns.get("total_risks", 0),
        "total_opportunities": patterns.get("total_opportunities", 0),
        "quick_wins": quick_wins,
        "health_counts": health_counts,
    }


# ======================== PDF GENERATION ========================

def generate_pdf(results: Dict) -> io.BytesIO:
    """Generate a stunning, executive-grade PDF analysis report."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=20 * mm, bottomMargin=18 * mm,
        leftMargin=18 * mm, rightMargin=18 * mm,
    )
    styles = getSampleStyleSheet()
    W = A4[0] - 36 * mm  # usable width

    # Custom styles
    cover_title = ParagraphStyle("CT", parent=styles["Title"], fontSize=34, textColor=BRAND_BLUE,
                                  spaceAfter=4, alignment=TA_LEFT, fontName="Helvetica-Bold")
    cover_sub = ParagraphStyle("CS", parent=styles["Normal"], fontSize=16, textColor=ACCENT_CYAN,
                                spaceAfter=20, fontName="Helvetica")
    h1 = ParagraphStyle("H1R", parent=styles["Heading1"], fontSize=20, textColor=BRAND_BLUE,
                          spaceBefore=20, spaceAfter=10, fontName="Helvetica-Bold")
    h2 = ParagraphStyle("H2R", parent=styles["Heading2"], fontSize=14, textColor=NAVY,
                          spaceBefore=12, spaceAfter=6, fontName="Helvetica-Bold")
    body = ParagraphStyle("BR", parent=styles["BodyText"], fontSize=10.5, spaceAfter=6,
                           leading=16, textColor=colors.Color(0.15, 0.15, 0.15),
                           fontName="Helvetica", alignment=TA_JUSTIFY)
    caption = ParagraphStyle("CAP", parent=styles["Normal"], fontSize=9, textColor=colors.Color(0.45, 0.45, 0.45),
                              spaceBefore=4, spaceAfter=10, alignment=TA_CENTER, fontName="Helvetica-Oblique")
    metric_val = ParagraphStyle("MV", parent=styles["Normal"], fontSize=24, fontName="Helvetica-Bold",
                                 textColor=BRAND_BLUE, alignment=TA_CENTER, spaceAfter=2)
    metric_lbl = ParagraphStyle("ML", parent=styles["Normal"], fontSize=9, textColor=colors.Color(0.4, 0.4, 0.4),
                                 alignment=TA_CENTER, spaceAfter=2, fontName="Helvetica")

    scores = results.get("political_scores", {})
    patterns = results.get("strategic_patterns", {})
    strategy = results.get("strategy", {})
    metadata = results.get("metadata", {})
    area_scores = scores.get("area_scores", [])
    avail = scores.get("available_scores", [])
    m = _compute_report_metrics(scores, patterns)
    party_name = metadata.get("party_name", "")

    elements = []

    # =================== COVER PAGE ===================
    elements.append(Spacer(1, 50))
    elements.append(HRFlowable(width="100%", thickness=3, color=BRAND_BLUE, spaceAfter=15))
    elements.append(Paragraph("POLITICAL ANALYSER", cover_title))
    elements.append(Paragraph("Deep Intelligence Report", cover_sub))
    if party_name:
        party_style = ParagraphStyle("PARTY", parent=styles["Normal"], fontSize=20,
                                     textColor=BRAND_BLUE, fontName="Helvetica-Bold",
                                     spaceBefore=6, spaceAfter=10)
        elements.append(Paragraph(party_name, party_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=DIVIDER, spaceAfter=20))

    cover_info = []
    if party_name:
        cover_info.append(f"<b>Party / Candidate:</b> {party_name}")
    cover_info += [
        f"<b>Dataset:</b> {metadata.get('filename', 'N/A')}",
        f"<b>Records Analysed:</b> {metadata.get('row_count', 0):,}",
        f"<b>Zones Detected:</b> {m['total_zones']}",
        f"<b>Score Dimensions:</b> {len(avail)}",
        f"<b>Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
    ]
    for line in cover_info:
        elements.append(Paragraph(line, body))

    elements.append(Spacer(1, 25))

    # Key metrics on cover (3 column)
    _metric_cell = lambda val, label: [
        Paragraph(val, metric_val),
        Paragraph(label, metric_lbl),
    ]
    metrics_data = [[
        _metric_cell(f"{m['avg_phi']:.1f}", "AVG POLITICAL HEALTH INDEX"),
        _metric_cell(f"{m['strongholds']}", "STRONGHOLD ZONES"),
        _metric_cell(f"{m['total_risks']}", "RISK ALERTS DETECTED"),
    ]]
    mt = Table(metrics_data, colWidths=[W / 3] * 3)
    mt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 1, DIVIDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, DIVIDER),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(mt)
    elements.append(PageBreak())

    # =================== EXECUTIVE SUMMARY ===================
    elements.append(Paragraph("1. Executive Summary", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))

    es = strategy.get("executive_summary", "")
    if es:
        elements.append(Paragraph(es, body))
    ha = strategy.get("overall_health_assessment", "")
    if ha:
        elements.append(Paragraph(f"<b>Overall Health Assessment:</b> {ha}", body))
    elements.append(Spacer(1, 8))

    # Key metrics row 2
    metrics2 = [[
        _metric_cell(f"{m['spread']:.0f}", "PHI SPREAD (MAX-MIN)"),
        _metric_cell(f"{m['critical']}", "AT-RISK ZONES"),
        _metric_cell(f"{m['quick_wins']}", "QUICK WIN OPPORTUNITIES"),
    ]]
    mt2 = Table(metrics2, colWidths=[W / 3] * 3)
    mt2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 1, DIVIDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, DIVIDER),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(mt2)
    elements.append(Spacer(1, 10))

    # Strongest / Weakest callout
    if m["strongest"]:
        elements.append(Paragraph(
            f'<b>Strongest Dimension:</b> {DIM_LABELS.get(m["strongest"][0], m["strongest"][0])} '
            f'(avg {m["strongest"][1]:.1f}/100) — {DIM_EXPLANATIONS.get(m["strongest"][0], "")}', body))
    if m["weakest"]:
        elements.append(Paragraph(
            f'<b>Weakest Dimension:</b> {DIM_LABELS.get(m["weakest"][0], m["weakest"][0])} '
            f'(avg {m["weakest"][1]:.1f}/100) — {DIM_EXPLANATIONS.get(m["weakest"][0], "")}', body))

    elements.append(PageBreak())

    # =================== ZONE HEALTH OVERVIEW ===================
    elements.append(Paragraph("2. Zone Health Overview", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))
    elements.append(Paragraph(
        "The Political Health Index (PHI) is a composite score from 0-100 synthesised from all available "
        "dimensions: electoral support, voter sentiment, ground mobilization, organisational strength, and "
        "financial health. Higher scores indicate zones where your political position is dominant.", body))

    if area_scores:
        chart_buf = _health_ranking_chart(area_scores)
        elements.append(RLImage(chart_buf, width=W, height=min(320, len(area_scores[:15]) * 22 + 70)))
        elements.append(Paragraph("Figure 1: Zone Health Rankings by Political Health Index", caption))

    # Distribution pie
    if area_scores:
        pie_buf = _health_distribution_pie(area_scores)
        elements.append(RLImage(pie_buf, width=260, height=260))
        elements.append(Paragraph("Figure 2: Zone Health Classification Distribution", caption))

    elements.append(PageBreak())

    # =================== PHI TABLE ===================
    elements.append(Paragraph("3. Detailed Zone Scores", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))

    header_row = ["Zone", "PHI", "Health"]
    for k in avail:
        header_row.append(DIM_LABELS.get(k, k)[:12])

    table_data = [header_row]
    for a in area_scores[:25]:
        row = [a["area_name"]]
        phi = a.get("political_health_index")
        row.append(f"{phi:.1f}" if phi else "—")
        row.append(a.get("health_label", "—").title())
        for k in avail:
            v = a.get(k)
            row.append(f"{v:.1f}" if v else "—")
        table_data.append(row)

    n_cols = len(header_row)
    col_w = max(45, (W - 105) / max(n_cols - 3, 1))
    col_widths = [105, 42, 58] + [col_w] * (n_cols - 3)

    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), BRAND_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.Color(0.97, 0.97, 0.98), WHITE]),
        ("GRID", (0, 0), (-1, -1), 0.4, DIVIDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
    ]

    # Color-code PHI cells
    for i, a in enumerate(area_scores[:25], start=1):
        lbl = a.get("health_label", "unknown")
        c_map = {
            "stronghold": colors.Color(0.85, 1, 0.88),
            "favorable": colors.Color(0.9, 1, 0.9),
            "competitive": colors.Color(1, 0.97, 0.8),
            "vulnerable": colors.Color(1, 0.92, 0.82),
            "critical": colors.Color(1, 0.88, 0.88),
        }
        bg_c = c_map.get(lbl)
        if bg_c:
            style_cmds.append(("BACKGROUND", (1, i), (2, i), bg_c))

    t.setStyle(TableStyle(style_cmds))
    elements.append(t)
    elements.append(Paragraph("Table 1: Political Health Index and dimension scores per zone", caption))
    elements.append(PageBreak())

    # =================== DIMENSION DEEP DIVE ===================
    elements.append(Paragraph("4. Dimension Analysis", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))

    elements.append(Paragraph(
        "Each zone is scored across five political dimensions. The following charts compare "
        "these dimensions both as aggregate averages and per-zone breakdowns.", body))

    # Average dimension bars
    dim_bar_buf = _dimension_avg_bars(area_scores, avail)
    elements.append(RLImage(dim_bar_buf, width=W, height=max(140, len(avail) * 42)))
    elements.append(Paragraph("Figure 3: Average Score by Political Dimension", caption))

    # Dimension explanations
    elements.append(Paragraph("Understanding Each Dimension:", h2))
    for k in avail:
        lbl = DIM_LABELS.get(k, k)
        desc = DIM_EXPLANATIONS.get(k, "")
        avg = m["dim_avgs"].get(k)
        avg_str = f" (Current Avg: {avg:.1f}/100)" if avg else ""
        elements.append(Paragraph(f"<b>{lbl}{avg_str}:</b> {desc}", body))

    elements.append(Spacer(1, 10))

    # Grouped comparison chart
    comp_buf = _dimension_comparison_chart(area_scores, avail)
    elements.append(RLImage(comp_buf, width=W, height=260))
    elements.append(Paragraph("Figure 4: Dimension Score Comparison Across Zones", caption))
    elements.append(PageBreak())

    # =================== RADAR PROFILES ===================
    elements.append(Paragraph("5. Zone Profiles (Radar Analysis)", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))
    elements.append(Paragraph(
        "Radar charts show the multi-dimensional political profile of each zone. "
        "Zones with balanced, full coverage indicate strong all-round performance, "
        "while irregular shapes reveal specific strengths and vulnerabilities.", body))

    # Show radar for top 4 zones
    for i in range(0, min(4, len(area_scores)), 1):
        area = area_scores[i]
        radar_buf = _styled_radar(area, avail)
        elements.append(RLImage(radar_buf, width=240, height=240))
        phi = area.get("political_health_index")
        lbl = area.get("health_label", "").title()
        elements.append(Paragraph(
            f"Figure: {area['area_name']} — PHI {f'{phi:.1f}' if phi else 'N/A'} ({lbl})", caption))

    elements.append(PageBreak())

    # =================== RISK ANALYSIS ===================
    risks = patterns.get("all_risks", [])
    elements.append(Paragraph("6. Risk Analysis", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))
    elements.append(Paragraph(
        f"The analysis detected <b>{len(risks)} risk signals</b> across {m['total_zones']} zones. "
        f"Risk density is <b>{m['risk_density']:.2f} per zone</b>. "
        "Anything above 1.5 indicates overlapping structural weaknesses requiring coordinated intervention.", body))

    if risks:
        sev_colors = {
            "critical": colors.Color(0.94, 0.27, 0.27),
            "high": colors.Color(0.98, 0.45, 0.09),
            "medium": colors.Color(0.92, 0.7, 0.04),
            "low": colors.Color(0.22, 0.51, 0.83),
        }
        risk_data = [["Severity", "Zone", "Risk Pattern", "Recommendation"]]
        for r in risks[:12]:
            risk_data.append([
                r["severity"].upper(),
                r["area_name"],
                f"{r['name']}: {r['description'][:60]}",
                r["recommendation"][:80],
            ])
        rt = Table(risk_data, colWidths=[55, 70, W * 0.38, W * 0.32], repeatRows=1)
        rs_cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.3, 0.05, 0.05)),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.Color(1, 0.97, 0.97), WHITE]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.Color(0.85, 0.85, 0.85)),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]
        for i, r in enumerate(risks[:12], start=1):
            sc = sev_colors.get(r["severity"], sev_colors["medium"])
            rs_cmds.append(("TEXTCOLOR", (0, i), (0, i), sc))
            rs_cmds.append(("FONTNAME", (0, i), (0, i), "Helvetica-Bold"))
        rt.setStyle(TableStyle(rs_cmds))
        elements.append(rt)
        elements.append(Paragraph("Table 2: Detected risk patterns with severity and recommended actions", caption))

    elements.append(PageBreak())

    # =================== OPPORTUNITY MATRIX ===================
    elements.append(Paragraph("7. Opportunity-Effort Matrix", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))
    elements.append(Paragraph(
        "Each zone is plotted by the effort needed to improve it (based on organisational, financial, "
        "and mobilization capacity) versus the potential electoral gain (voter headroom x sentiment). "
        "Focus resources on zones in the <b>Quick Wins</b> quadrant for highest ROI.", body))

    matrix = patterns.get("opportunity_matrix", [])
    if matrix:
        opp_buf = _opportunity_matrix_chart(matrix)
        elements.append(RLImage(opp_buf, width=W, height=290))
        elements.append(Paragraph("Figure 5: Opportunity-Effort Matrix", caption))

        # Quadrant summary table
        q_data = [["Quadrant", "Zones", "Strategy"]]
        qstrats = {
            "Quick Wins": "High gain, low effort — deploy resources immediately.",
            "Strategic Investments": "High gain, high effort — worth sustained commitment.",
            "Maintain & Protect": "Low gain, low effort — maintain current posture.",
            "Deprioritize": "Low gain, high effort — minimise resource allocation.",
        }
        for q, strat in qstrats.items():
            zones = [i["area_name"] for i in matrix if i["quadrant"] == q]
            q_data.append([q, ", ".join(zones) if zones else "None", strat])

        qt = Table(q_data, colWidths=[100, W * 0.35, W * 0.40], repeatRows=1)
        qt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_BG, WHITE]),
            ("GRID", (0, 0), (-1, -1), 0.4, DIVIDER),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        elements.append(qt)
        elements.append(Paragraph("Table 3: Quadrant classification with recommended strategy", caption))

    elements.append(PageBreak())

    # =================== STRATEGIC RECOMMENDATIONS ===================
    elements.append(Paragraph("8. Strategic Recommendations", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))

    recs = strategy.get("tactical_recommendations", [])
    if recs:
        for i, rec in enumerate(recs, 1):
            prio = rec.get("priority", "medium").upper()
            elements.append(Paragraph(f"<b>Recommendation {i} [{prio}]: {rec.get('title', '')}</b>", h2))
            elements.append(Paragraph(rec.get("description", ""), body))
            targets = rec.get("target_zones", [])
            if targets:
                elements.append(Paragraph(f"<i>Target Zones: {', '.join(targets)}</i>", body))
            impact = rec.get("expected_impact", "")
            if impact:
                elements.append(Paragraph(f"<i>Expected Impact: {impact}</i>", body))
            elements.append(Spacer(1, 6))

    # =================== METHODOLOGY ===================
    elements.append(PageBreak())
    elements.append(Paragraph("Appendix: Methodology", h1))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=BRAND_BLUE, spaceAfter=10))
    elements.append(Paragraph(
        "<b>Column Classification:</b> AI-powered (Groq LLM) classification of dataset columns "
        "into 7 political categories: Electoral Performance, Voter Sentiment, Outreach &amp; Mobilization, "
        "Fundraising, Organisational Strength, Demographics, and Geographic Identifiers.", body))
    elements.append(Paragraph(
        "<b>Score Computation:</b> Per-dimension min-max normalisation across geographic zones "
        "to [0, 100]. Text columns analysed with VADER sentiment (compound score mapped to 0-100). "
        "PHI = weighted average of available dimensions (Support 30%, Sentiment 20%, Mobilization 20%, "
        "Organisation 15%, Finance 15%).", body))
    elements.append(Paragraph(
        "<b>Pattern Detection:</b> Rule-based engine checking 10 strategic patterns (6 risk types, "
        "4 opportunity types) against zone scores. Opportunity matrix uses organisational capacity as "
        "effort proxy and voter headroom x sentiment as gain proxy.", body))
    elements.append(Paragraph(
        "<b>Strategic Recommendations:</b> Generated by Groq LLM (llama-3.3-70b-versatile) when "
        "available, with rule-based fallback ensuring recommendations are always produced.", body))
    elements.append(Spacer(1, 15))
    elements.append(HRFlowable(width="100%", thickness=1, color=DIVIDER, spaceAfter=8))
    elements.append(Paragraph(
        f"Report generated by Political Analyser on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}. "
        "This report is confidential and intended for authorised campaign personnel only.",
        ParagraphStyle("FT", parent=body, fontSize=8, textColor=colors.Color(0.55, 0.55, 0.55),
                        alignment=TA_CENTER)))

    doc.build(elements)
    buffer.seek(0)
    return buffer


# ======================== PPT GENERATION ========================

def generate_ppt(results: Dict) -> io.BytesIO:
    """Generate a stunning, executive-grade PPT presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    scores = results.get("political_scores", {})
    patterns = results.get("strategic_patterns", {})
    strategy = results.get("strategy", {})
    metadata = results.get("metadata", {})
    area_scores = scores.get("area_scores", [])
    avail = scores.get("available_scores", [])
    m = _compute_report_metrics(scores, patterns)
    party_name = metadata.get("party_name", "")

    # ---- helpers ----

    def _light_bg(slide):
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor(248, 250, 252)  # slate-50

    def _add_title_bar(slide, title_text, subtitle_text=""):
        """Add a branded top bar with title."""
        line = slide.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(0.06))
        line.fill.solid()
        line.fill.fore_color.rgb = PPT_BLUE
        line.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.3), Inches(11), Inches(0.5))
        p = tb.text_frame.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(30)
        p.font.bold = True
        p.font.color.rgb = PPT_DARK

        if subtitle_text:
            tb2 = slide.shapes.add_textbox(Inches(0.6), Inches(0.75), Inches(11), Inches(0.3))
            p2 = tb2.text_frame.paragraphs[0]
            p2.text = subtitle_text
            p2.font.size = Pt(14)
            p2.font.color.rgb = PPT_GRAY

    def _add_metric_box(slide, left, top, width, height, value, label, color=PPT_BLUE):
        """Add a metric card with value and label."""
        from pptx.enum.shapes import MSO_SHAPE
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(241, 245, 249)  # slate-100
        box.line.color.rgb = RGBColor(203, 213, 225)  # slate-300
        box.line.width = Pt(1)

        tf = box.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = str(value)
        p1.font.size = Pt(32)
        p1.font.bold = True
        p1.font.color.rgb = color
        p1.alignment = PP_ALIGN.CENTER

        p2 = tf.add_paragraph()
        p2.text = label
        p2.font.size = Pt(10)
        p2.font.color.rgb = PPT_GRAY
        p2.alignment = PP_ALIGN.CENTER

    def _add_text_box(slide, left, top, width, height, lines, font_size=14, color=PPT_DARK):
        tb = slide.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = line
            p.font.size = Pt(font_size)
            p.font.color.rgb = color
            p.space_after = Pt(6)

    # =================== SLIDE 1: COVER ===================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(s1)

    # Accent bar
    line = s1.shapes.add_shape(1, Inches(0), Inches(3.2), prs.slide_width, Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = PPT_BLUE
    line.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1), Inches(1.8), Inches(11), Inches(1.2))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "POLITICAL ANALYSER"
    p.font.size = Pt(52)
    p.font.bold = True
    p.font.color.rgb = PPT_DARK
    p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "Deep Intelligence Report"
    p2.font.size = Pt(22)
    p2.font.color.rgb = PPT_BLUE
    p2.alignment = PP_ALIGN.CENTER

    if party_name:
        p_party = tf.add_paragraph()
        p_party.text = party_name
        p_party.font.size = Pt(28)
        p_party.font.bold = True
        p_party.font.color.rgb = PPT_BLUE
        p_party.alignment = PP_ALIGN.CENTER
        p_party.space_before = Pt(12)

    tb2 = s1.shapes.add_textbox(Inches(2), Inches(3.6), Inches(9), Inches(2))
    tf2 = tb2.text_frame
    info_lines = []
    if party_name:
        info_lines.append(f"Party / Candidate: {party_name}")
    info_lines += [
        f"Dataset: {metadata.get('filename', 'N/A')}",
        f"{metadata.get('row_count', 0):,} Records | {m['total_zones']} Zones | {len(avail)} Dimensions",
        f"{datetime.now().strftime('%B %d, %Y')}",
    ]
    for il in info_lines:
        p = tf2.add_paragraph()
        p.text = il
        p.font.size = Pt(16)
        p.font.color.rgb = PPT_GRAY
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(8)

    # =================== SLIDE 2: KEY METRICS ===================
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(s2)
    _add_title_bar(s2, "Key Analysis Metrics", "High-level indicators of political health and campaign readiness")

    box_w, box_h = Inches(2.8), Inches(1.6)
    gap = Inches(0.35)
    start_left = Inches(0.6)
    row1_top = Inches(1.5)
    row2_top = Inches(3.5)

    metrics_list = [
        (f"{m['avg_phi']:.1f}", "Avg PHI", PPT_BLUE),
        (f"{m['strongholds']}", "Strongholds", PPT_GREEN),
        (f"{m['critical']}", "At-Risk Zones", PPT_RED),
        (f"{m['total_risks']}", "Risk Alerts", PPT_AMBER),
        (DIM_LABELS.get(m["strongest"][0], "N/A")[:18] if m["strongest"] else "N/A",
         f"Strongest ({m['strongest'][1]:.0f})" if m["strongest"] else "Strongest", PPT_GREEN),
        (DIM_LABELS.get(m["weakest"][0], "N/A")[:18] if m["weakest"] else "N/A",
         f"Weakest ({m['weakest'][1]:.0f})" if m["weakest"] else "Weakest", PPT_RED),
        (f"{m['spread']:.0f}", "PHI Spread", PPT_CYAN),
        (f"{m['quick_wins']}", "Quick Wins", PPT_GREEN),
    ]

    for i, (val, lbl, clr) in enumerate(metrics_list):
        row = i // 4
        col = i % 4
        left = start_left + col * (box_w + gap)
        top = row1_top if row == 0 else row2_top
        _add_metric_box(s2, left, top, box_w, box_h, val, lbl, clr)

    # Explanations
    exp_tb = s2.shapes.add_textbox(Inches(0.6), Inches(5.5), Inches(12), Inches(1.5))
    exp_tf = exp_tb.text_frame
    exp_tf.word_wrap = True
    explanations = [
        "PHI: Composite index (0-100) combining support, sentiment, mobilization, organization & finance.",
        f"Strongholds: Zones with PHI >= 75. At-Risk: PHI < 40. Quick Wins: High gain, low effort zones.",
        f"PHI Spread of {m['spread']:.0f} indicates {'high inequality across zones' if m['spread'] > 50 else 'moderate variation' if m['spread'] > 30 else 'relatively uniform performance'}.",
    ]
    for exp in explanations:
        p = exp_tf.add_paragraph()
        p.text = exp
        p.font.size = Pt(11)
        p.font.color.rgb = PPT_GRAY
        p.space_after = Pt(4)

    # =================== SLIDE 3: HEALTH RANKINGS ===================
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(s3)
    _add_title_bar(s3, "Zone Health Rankings", "Political Health Index (PHI) — colour coded by health classification")

    if area_scores:
        chart_buf = _health_ranking_chart(area_scores, dark_bg=False)
        chart_buf.seek(0)
        s3.shapes.add_picture(chart_buf, Inches(0.4), Inches(1.3), Inches(7.5), Inches(5.5))

    # Zone health summary on right side
    zone_lines = []
    for lbl_key, count in sorted(m["health_counts"].items(), key=lambda x: -x[1]):
        zone_lines.append(f"  {lbl_key.title()}: {count} zones")
    zone_lines.insert(0, "Health Distribution:")
    _add_text_box(s3, Inches(8.3), Inches(1.5), Inches(4.5), Inches(4), zone_lines, font_size=14)

    # =================== SLIDE 4: DIMENSION ANALYSIS ===================
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(s4)
    _add_title_bar(s4, "Dimension Score Analysis", "Average scores across all zones by political dimension")

    dim_bar_buf = _dimension_avg_bars(area_scores, avail)
    dim_bar_buf.seek(0)
    s4.shapes.add_picture(dim_bar_buf, Inches(0.4), Inches(1.4), Inches(7), Inches(4.5))

    dim_lines = []
    for k in avail:
        avg = m["dim_avgs"].get(k)
        lbl = DIM_LABELS.get(k, k)
        if avg is not None:
            dim_lines.append(f"{lbl}: {avg:.1f}/100")
            dim_lines.append(f"  {DIM_EXPLANATIONS.get(k, '')[:90]}")
            dim_lines.append("")
    _add_text_box(s4, Inches(7.8), Inches(1.4), Inches(5), Inches(5.5), dim_lines, font_size=11)

    # =================== SLIDE 5: DIMENSION COMPARISON ===================
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(s5)
    _add_title_bar(s5, "Zone Dimension Comparison", "How each zone performs across all five political dimensions")

    comp_buf = _dimension_comparison_chart(area_scores, avail)
    comp_buf.seek(0)
    s5.shapes.add_picture(comp_buf, Inches(0.4), Inches(1.3), Inches(12.5), Inches(5.5))

    # =================== SLIDE 6: RADAR PROFILES ===================
    for i in range(0, min(4, len(area_scores)), 2):
        sr = prs.slides.add_slide(prs.slide_layouts[6])
        _light_bg(sr)
        left_area = area_scores[i] if i < len(area_scores) else None
        right_area = area_scores[i + 1] if i + 1 < len(area_scores) else None

        title = "Zone Profiles — Radar Analysis"
        _add_title_bar(sr, title,
                       "Multi-dimensional political profile showing strengths and vulnerabilities")

        if left_area:
            r_buf = _styled_radar(left_area, avail, dark_bg=False)
            r_buf.seek(0)
            sr.shapes.add_picture(r_buf, Inches(0.3), Inches(1.3), Inches(6), Inches(5.8))
        if right_area:
            r_buf2 = _styled_radar(right_area, avail, dark_bg=False)
            r_buf2.seek(0)
            sr.shapes.add_picture(r_buf2, Inches(6.8), Inches(1.3), Inches(6), Inches(5.8))

    # =================== SLIDE: RISK ALERTS ===================
    risks = patterns.get("all_risks", [])
    if risks:
        sr = prs.slides.add_slide(prs.slide_layouts[6])
        _light_bg(sr)
        _add_title_bar(sr, "Risk Alerts",
                       f"{len(risks)} risks detected — density {m['risk_density']:.2f} per zone")

        risk_lines = []
        for r in risks[:10]:
            sev = r["severity"].upper()
            risk_lines.append(f"[{sev}] {r['area_name']}: {r['name']}")
            risk_lines.append(f"    {r['description'][:80]}")
            risk_lines.append(f"    -> {r['recommendation'][:80]}")
            risk_lines.append("")
        _add_text_box(sr, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), risk_lines, font_size=12)

    # =================== SLIDE: OPPORTUNITY MATRIX ===================
    matrix = patterns.get("opportunity_matrix", [])
    if matrix:
        so = prs.slides.add_slide(prs.slide_layouts[6])
        _light_bg(so)
        _add_title_bar(so, "Opportunity-Effort Matrix",
                       "Zone placement based on gain potential vs effort required")

        opp_buf = _opportunity_matrix_chart(matrix)
        opp_buf.seek(0)
        so.shapes.add_picture(opp_buf, Inches(0.3), Inches(1.3), Inches(7.5), Inches(5.5))

        qlines = ["Quadrant Breakdown:"]
        for q in ["Quick Wins", "Strategic Investments", "Maintain & Protect", "Deprioritize"]:
            zones = [i["area_name"] for i in matrix if i["quadrant"] == q]
            qlines.append(f"{q}: {', '.join(zones[:5]) if zones else 'None'}")
        _add_text_box(so, Inches(8.2), Inches(1.5), Inches(4.5), Inches(4), qlines, font_size=13)

    # =================== SLIDE: STRATEGIC RECOMMENDATIONS ===================
    ss = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(ss)
    _add_title_bar(ss, "Strategic Recommendations",
                   f"AI-powered insights ({strategy.get('source', 'rule_based')})")

    es = strategy.get("executive_summary", "")
    recs = strategy.get("tactical_recommendations", [])
    strat_lines = []
    if es:
        strat_lines.append(es[:250])
        strat_lines.append("")

    for rec in recs[:5]:
        prio = rec.get("priority", "medium").upper()
        strat_lines.append(f"[{prio}] {rec.get('title', '')}")
        strat_lines.append(f"    {rec.get('description', '')[:120]}")
        targets = rec.get("target_zones", [])
        if targets:
            strat_lines.append(f"    Targets: {', '.join(targets[:4])}")
        impact = rec.get("expected_impact", "")
        if impact:
            strat_lines.append(f"    Impact: {impact[:100]}")
        strat_lines.append("")

    _add_text_box(ss, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), strat_lines, font_size=13)

    # =================== SLIDE: CLOSING ===================
    sc = prs.slides.add_slide(prs.slide_layouts[6])
    _light_bg(sc)

    line = sc.shapes.add_shape(1, Inches(0), Inches(3.2), prs.slide_width, Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = PPT_BLUE
    line.line.fill.background()

    tb = sc.shapes.add_textbox(Inches(1), Inches(2.2), Inches(11), Inches(1))
    p = tb.text_frame.paragraphs[0]
    p.text = "POLITICAL ANALYSER"
    p.font.size = Pt(42)
    p.font.bold = True
    p.font.color.rgb = PPT_DARK
    p.alignment = PP_ALIGN.CENTER

    p2 = tb.text_frame.add_paragraph()
    p2.text = "Confidential | For Authorised Personnel Only"
    p2.font.size = Pt(16)
    p2.font.color.rgb = PPT_GRAY
    p2.alignment = PP_ALIGN.CENTER

    p3 = tb.text_frame.add_paragraph()
    p3.text = f"Generated {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
    p3.font.size = Pt(14)
    p3.font.color.rgb = PPT_GRAY
    p3.alignment = PP_ALIGN.CENTER

    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer
