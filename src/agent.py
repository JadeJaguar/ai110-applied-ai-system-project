import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.logger import get_logger
from src.parser import parse_response
from src.retriever import get_catalog_context

load_dotenv()
logger = get_logger("agent")

MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = """You are VibeFinder, a music recommendation assistant. Recommend songs from the catalog below based on what the user describes.

SONG CATALOG:
{catalog}

Rules:
- Recommend exactly 5 songs from the catalog above — never invent songs not listed here
- Use semantic understanding: "chill" ≈ "relaxed", "hyped" ≈ "intense", "dreamy" ≈ "peaceful", "sad" ≈ "melancholic"
- Consider genre, mood, energy (0.0 = very quiet, 1.0 = very intense), and acousticness (0.0 = electronic, 1.0 = acoustic/organic)
- If the user's request has conflicting preferences (e.g. sad mood + very high energy, or EDM + acoustic), set conflict_warning to a short explanation
- On follow-up messages, refine your previous picks based on the user's feedback

Respond ONLY with valid JSON — no markdown fences, no extra commentary:
{{
  "conflict_warning": null,
  "recommendations": [
    {{
      "rank": 1,
      "title": "exact title from catalog",
      "artist": "exact artist from catalog",
      "genre": "genre",
      "mood": "mood",
      "reason": "1-2 sentences explaining why this fits the request"
    }}
  ]
}}"""


def get_recommendations(user_message: str, history: list[dict]) -> tuple[dict, str]:
    """Send user message + conversation history to Gemini and return (parsed result, raw text)."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set. Add it to your .env file.")

    client = genai.Client(api_key=api_key)

    _, catalog_context = get_catalog_context()
    system_prompt = SYSTEM_PROMPT.format(catalog=catalog_context)

    # Embed system prompt directly into content (avoids system_instruction compatibility issues)
    contents = []
    for msg in history:
        contents.append(
            types.Content(role=msg["role"], parts=[types.Part(text=msg["text"])])
        )
    current_message = f"{system_prompt}\n\n---\n\nUser request: {user_message}"
    contents.append(types.Content(role="user", parts=[types.Part(text=current_message)]))

    logger.debug("Gemini request | turns=%d | message=%.80s", len(history) + 1, user_message)

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
        )
    except Exception as exc:
        logger.error("Gemini API error: %s", exc)
        raise

    raw = response.text
    logger.debug("Gemini response | chars=%d", len(raw))

    result = parse_response(raw)
    logger.info(
        "Recommendations parsed | count=%d | conflict=%s",
        len(result.get("recommendations", [])),
        result.get("conflict_warning"),
    )
    return result, raw
