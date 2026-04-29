import json
import re

from src.logger import get_logger

logger = get_logger("parser")


def _fallback() -> dict:
    return {"conflict_warning": None, "recommendations": [], "parse_error": True}


def parse_response(raw: str) -> dict:
    """Extract structured JSON recommendations from Gemini's raw response text."""
    # Direct parse — must be a dict, not a list or scalar
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # Strip markdown code fences then parse
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    if fenced:
        try:
            parsed = json.loads(fenced.group(1))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    # Find first JSON object anywhere in the text
    obj = re.search(r"\{.*\}", raw, re.DOTALL)
    if obj:
        try:
            parsed = json.loads(obj.group(0))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    logger.warning("Could not parse Gemini response as JSON | preview=%s", raw[:200])
    result = _fallback()
    result["raw"] = raw
    return result
