"""
supervisor_agent.py

Minimal supervisor agent. Reads raw headlines from headlines.json, decides
which of the four tools each one should go to (discard / update_kb /
brief_interrogate / simulate), and writes supervisor_decisions.json for
interpret_output.py to consume.

Replace `decide()` with an LLM-driven classifier if you want the supervisor's
routing logic itself to be model-driven rather than heuristic.
"""

import json
import os
from llm_router import route

HEADLINES_PATH = os.path.join(os.path.dirname(__file__), "headlines.json")
DECISIONS_PATH = os.path.join(os.path.dirname(__file__), "supervisor_decisions.json")

HIGH_IMPACT_KEYWORDS = ["blocked", "shortage", "cuts", "crisis", "sanction", "ban", "attack", "war"]
TACTICAL_KEYWORDS = ["maintenance", "minor", "scheduled", "routine"]
IRRELEVANT_KEYWORDS = ["weather", "sports", "celebrity", "entertainment"]


def decide(headline: str, context: str = "") -> str:
    """Heuristic routing. Swap this out for an LLM call for smarter decisions."""
    text = f"{headline} {context}".lower()

    if any(k in text for k in IRRELEVANT_KEYWORDS):
        return "discard"
    if any(k in text for k in HIGH_IMPACT_KEYWORDS):
        return "simulate"
    if any(k in text for k in TACTICAL_KEYWORDS):
        return "update_kb"
    return "brief_interrogate"


def load_headlines(path: str = HEADLINES_PATH) -> list[dict]:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"No headlines file found at {path}. Create it with a list of "
            '{"headline": "...", "context": "..."} objects.'
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run(headlines_path: str = HEADLINES_PATH, decisions_path: str = DECISIONS_PATH) -> list[dict]:
    headlines = load_headlines(headlines_path)
    decisions = []

    for item in headlines:
        headline = item["headline"]
        context = item.get("context", "")
                decision, routed_by = route(headline, context, decide)
        decisions.append({"headline": headline, "context": context, "decision": decision, "routed_by": routed_by})
    
    with open(decisions_path, "w", encoding="utf-8") as f:
        json.dump(decisions, f, indent=2)

    print(f"Routed {len(decisions)} headlines -> {decisions_path}")
    return decisions


if __name__ == "__main__":
    run()
