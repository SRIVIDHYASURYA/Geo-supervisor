"""Tool 3: brief_interrogate() - Generate a strategic brief and validate relevance."""

import re
from datetime import datetime, timezone

from .llm_client import get_structured_analysis

KNOWN_SOURCES = [
    "Reuters", "Bloomberg", "Financial Times", "Associated Press", "AP",
    "AFP", "PTI", "ANI", "The Hindu", "Economic Times", "Mint", "WSJ",
    "Wall Street Journal", "CNBC", "Nikkei", "South China Morning Post",
]

IMPACT_KEYWORDS = {
    "supply_chain": ["supply chain", "shipping", "port", "logistics", "container", "freight"],
    "energy": ["oil", "crude", "lng", "gas", "energy", "opec", "refinery"],
    "semiconductors": ["semiconductor", "chip", "tsmc", "foundry", "nm process"],
    "trade": ["tariff", "trade deal", "export", "import", "sanction", "wto"],
    "5G_infrastructure": ["5g", "telecom", "network rollout"],
    "currency": ["rupee", "currency", "forex", "exchange rate"],
    "agriculture": ["agriculture", "crop", "food", "fertilizer"],
    "manufacturing": ["manufacturing", "factory", "production cut", "plant"],
}


def _extract_sources(headline: str, context: str) -> list[str]:
    text = f"{headline} {context}"
    found = [s for s in KNOWN_SOURCES if re.search(re.escape(s), text, re.IGNORECASE)]
    return found or ["Unspecified news wire"]


def _extract_impact_areas(headline: str, context: str) -> list[str]:
    text = f"{headline} {context}".lower()
    areas = [area for area, keywords in IMPACT_KEYWORDS.items() if any(k in text for k in keywords)]
    return areas or ["general_strategic"]


def _heuristic_fallback(headline: str, context: str) -> dict:
    impact_areas = _extract_impact_areas(headline, context)
    sources = _extract_sources(headline, context)
    confidence = 0.85 if len(impact_areas) > 1 or context else 0.6
    return {
        "brief": (
            f"{headline}. This development touches {', '.join(impact_areas)} and "
            "warrants monitoring for downstream effects on India's supply chains."
        ),
        "sources": sources,
        "confidence": round(confidence, 2),
        "impact_areas": impact_areas,
        "interrogation_notes": (
            "Heuristic assessment: headline/context keywords indicate potential "
            f"strategic relevance in {', '.join(impact_areas)}."
        ),
    }


def brief_interrogate(headline: str, context: str = "") -> dict:
    """
    Generate a strategic brief, extract sources, and assess relevance.

    Args:
        headline: The news headline text.
        context: Optional strategic context.

    Returns:
        dict per the brief_interrogate schema.
    """
    fallback = _heuristic_fallback(headline, context)

    user_prompt = f"""Analyze this headline for strategic relevance to India's supply chains.

Headline: {headline}
Context: {context or "(none provided)"}

Respond with ONLY a JSON object with these exact keys:
{{
  "brief": "2-3 sentence strategic summary",
  "sources": ["list", "of", "sources"],
  "confidence": 0.0 to 1.0,
  "impact_areas": ["supply_chain", "energy", "semiconductors", etc.],
  "interrogation_notes": "why this is strategically relevant"
}}"""

    analysis = get_structured_analysis(user_prompt, fallback)

    result = {
        "action": "brief_interrogate",
        "headline": headline,
        "brief": analysis.get("brief", fallback["brief"]),
        "sources": analysis.get("sources", fallback["sources"]),
        "confidence": float(analysis.get("confidence", fallback["confidence"])),
        "impact_areas": analysis.get("impact_areas", fallback["impact_areas"]),
        "interrogation_notes": analysis.get("interrogation_notes", fallback["interrogation_notes"]),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return result
