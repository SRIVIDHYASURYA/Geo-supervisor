"""Tool 4: simulate() - Simulate forward strategic implications and scenarios."""

from datetime import datetime, timezone

from .brief_interrogate import _heuristic_fallback as _brief_fallback
from .llm_client import get_structured_analysis


def _heuristic_fallback(headline: str, context: str) -> dict:
    brief_data = _brief_fallback(headline, context)
    impact_areas = brief_data["impact_areas"]
    return {
        "brief": brief_data["brief"],
        "simulation_scenario": (
            f"If the situation described in '{headline}' persists or escalates, "
            f"expect knock-on effects across {', '.join(impact_areas)} within weeks."
        ),
        "timeline": {
            "immediate": "Markets and monitoring desks react; initial risk assessments circulated.",
            "short_term": "Early operational adjustments begin (rerouting, sourcing changes, price pass-through).",
            "medium_term": "Measurable impact on costs, inventories, or output in affected sectors.",
            "long_term": "Structural changes possible if conditions persist beyond 3 months.",
        },
        "simulated_outcomes": [
            f"Potential disruption in: {area}" for area in impact_areas
        ],
        "affected_sectors": impact_areas,
        "gdp_impact_estimate": "±0.1-0.3% GDP impact (heuristic estimate, low confidence)",
        "confidence": 0.55,
        "recommendation": "Monitor developments closely; escalate to brief_interrogate follow-up if situation evolves.",
    }


def simulate(headline: str, context: str = "") -> dict:
    """
    Simulate forward the cascading strategic implications of a headline.

    Args:
        headline: The news headline text.
        context: Optional strategic context.

    Returns:
        dict per the simulate schema.
    """
    fallback = _heuristic_fallback(headline, context)

    user_prompt = f"""Simulate forward the strategic implications of this headline for India.

Headline: {headline}
Context: {context or "(none provided)"}

Respond with ONLY a JSON object with these exact keys:
{{
  "brief": "2-3 sentence strategic summary",
  "simulation_scenario": "If X happens, then Y...",
  "timeline": {{
    "immediate": "within 1 week",
    "short_term": "1-4 weeks",
    "medium_term": "1-3 months",
    "long_term": "3+ months"
  }},
  "simulated_outcomes": ["specific outcome 1", "specific outcome 2"],
  "affected_sectors": ["sector1", "sector2"],
  "gdp_impact_estimate": "e.g. \\u00b10.5-1.2% GDP impact",
  "confidence": 0.0 to 1.0,
  "recommendation": "actionable recommendation"
}}"""

    analysis = get_structured_analysis(user_prompt, fallback)

    result = {
        "action": "simulate",
        "headline": headline,
        "brief": analysis.get("brief", fallback["brief"]),
        "simulation_scenario": analysis.get("simulation_scenario", fallback["simulation_scenario"]),
        "timeline": analysis.get("timeline", fallback["timeline"]),
        "simulated_outcomes": analysis.get("simulated_outcomes", fallback["simulated_outcomes"]),
        "affected_sectors": analysis.get("affected_sectors", fallback["affected_sectors"]),
        "gdp_impact_estimate": analysis.get("gdp_impact_estimate", fallback["gdp_impact_estimate"]),
        "confidence": float(analysis.get("confidence", fallback["confidence"])),
        "recommendation": analysis.get("recommendation", fallback["recommendation"]),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return result
