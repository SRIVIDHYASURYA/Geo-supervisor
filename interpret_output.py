"""
interpret_output.py

Reads supervisor decisions (produced by supervisor_agent.py) and dispatches
each headline to the appropriate tool: discard, update_kb, brief_interrogate,
or simulate. Logs every result to execution_results.json for audit.
"""

import json
import os

from tools import discard, update_kb, brief_interrogate, simulate

DECISIONS_PATH = os.path.join(os.path.dirname(__file__), "supervisor_decisions.json")
RESULTS_PATH = os.path.join(os.path.dirname(__file__), "execution_results.json")


def load_decisions(path: str = DECISIONS_PATH) -> list[dict]:
    """
    Load supervisor decisions. Each entry looks like:
    {
        "headline": "...",
        "context": "...",
        "decision": "discard" | "update_kb" | "brief_interrogate" | "simulate"
    }
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"No decisions file found at {path}. Run supervisor_agent.py first."
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dispatch(entry: dict) -> dict:
    """Route a single decision entry to its matching tool and return the result."""
    headline = entry["headline"]
    context = entry.get("context", "")
    decision = entry["decision"]

    if "discard" in decision:
        return discard(headline)
    if "update_kb" in decision:
        return update_kb(headline, context)
    if "brief_interrogate" in decision:
        return brief_interrogate(headline, context)
    if "simulate" in decision:
        return simulate(headline, context)

    raise ValueError(f"Unknown decision type: {decision!r} for headline: {headline!r}")


def run(decisions_path: str = DECISIONS_PATH, results_path: str = RESULTS_PATH) -> list[dict]:
    """Process all decisions and write the audit log."""
    decisions = load_decisions(decisions_path)
    results = []

    for entry in decisions:
        try:
            result = dispatch(entry)
        except Exception as exc:
            result = {
                "action": "error",
                "headline": entry.get("headline", "unknown"),
                "error": str(exc),
            }
        results.append(result)

    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Processed {len(results)} decisions -> {results_path}")
    return results


if __name__ == "__main__":
    run()
