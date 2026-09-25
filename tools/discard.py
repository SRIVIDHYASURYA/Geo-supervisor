"""Tool 1: discard() - Filter and mark irrelevant news."""

from datetime import datetime, timezone


def discard(headline: str) -> dict:
    """
    Mark a headline as irrelevant for strategic analysis.

    Args:
        headline: The news headline text.

    Returns:
        dict with action, headline, reason, and timestamp.
    """
    result = {
        "action": "discard",
        "headline": headline,
        "reason": "Not relevant for strategic analysis",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return result
