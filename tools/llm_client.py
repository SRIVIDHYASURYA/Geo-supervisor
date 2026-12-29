"""Shared LLM helper for brief_interrogate() and simulate().

Uses the Groq API when GROQ_API_KEY is set. Otherwise falls back to a
deterministic heuristic generator so the pipeline still runs offline / without
API credentials (useful for testing and CI).
"""

import json
import os

SYSTEM_PROMPT = (
    "You are a geopolitical analyst specializing in India's supply chain "
    "vulnerabilities. You analyze news headlines for strategic relevance and "
    "respond ONLY with valid JSON matching the schema you are given. No prose, "
    "no markdown fences, just the JSON object."
)

DEFAULT_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")


def _call_groq(user_prompt: str) -> str | None:
    """Call the Groq API. Returns the raw text response, or None on failure."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return None
    try:
        from groq import Groq

        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as exc:
        print(f"Groq call failed: {exc}")
        return None


def get_structured_analysis(user_prompt: str, fallback: dict) -> dict:
    """
    Try the LLM; parse JSON from its response. If the LLM is unavailable or
    returns unparseable output, return the provided heuristic fallback dict.
    """
    raw = _call_groq(user_prompt)
    if raw is None:
        return fallback
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return fallback
