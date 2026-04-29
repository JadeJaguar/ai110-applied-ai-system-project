"""
Unit tests for VibeFinder 2.0 core components.
All tests run offline — no API key required.

Run with: pytest tests/test_components.py -v
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.memory import ConversationMemory
from src.parser import parse_response
from src.retriever import format_catalog, load_catalog


# ---------------------------------------------------------------------------
# Retriever tests
# ---------------------------------------------------------------------------

def test_catalog_loads_all_songs():
    songs = load_catalog()
    assert len(songs) == 100, f"Expected 100 songs, got {len(songs)}"


def test_catalog_songs_have_required_fields():
    songs = load_catalog()
    required = {"id", "title", "artist", "genre", "mood", "energy", "tempo_bpm",
                "valence", "danceability", "acousticness"}
    for song in songs:
        assert required.issubset(song.keys()), f"Song {song.get('id')} missing fields"


def test_catalog_energy_values_in_range():
    songs = load_catalog()
    for song in songs:
        assert 0.0 <= song["energy"] <= 1.0, f"Energy out of range for song {song['id']}"


def test_catalog_acousticness_values_in_range():
    songs = load_catalog()
    for song in songs:
        assert 0.0 <= song["acousticness"] <= 1.0, f"Acousticness out of range for song {song['id']}"


def test_format_catalog_returns_string():
    songs = load_catalog()
    result = format_catalog(songs)
    assert isinstance(result, str)
    assert len(result) > 0


def test_format_catalog_contains_song_titles():
    songs = load_catalog()
    result = format_catalog(songs)
    assert "Sunrise City" in result
    assert "Library Rain" in result


# ---------------------------------------------------------------------------
# Parser tests
# ---------------------------------------------------------------------------

VALID_JSON = """{
  "conflict_warning": null,
  "recommendations": [
    {"rank": 1, "title": "Library Rain", "artist": "Paper Lanterns",
     "genre": "lofi", "mood": "chill", "reason": "Great match."}
  ]
}"""

MARKDOWN_WRAPPED = """```json
{
  "conflict_warning": null,
  "recommendations": [
    {"rank": 1, "title": "Library Rain", "artist": "Paper Lanterns",
     "genre": "lofi", "mood": "chill", "reason": "Great match."}
  ]
}
```"""

JSON_WITH_PREAMBLE = """Here are my recommendations:

{
  "conflict_warning": null,
  "recommendations": [
    {"rank": 1, "title": "Library Rain", "artist": "Paper Lanterns",
     "genre": "lofi", "mood": "chill", "reason": "Great match."}
  ]
}"""

CONFLICT_JSON = """{
  "conflict_warning": "EDM and acoustic are contradictory preferences.",
  "recommendations": []
}"""

MALFORMED = "Sorry, I cannot help with that request."


def test_parser_handles_clean_json():
    result = parse_response(VALID_JSON)
    assert result["conflict_warning"] is None
    assert len(result["recommendations"]) == 1
    assert result["recommendations"][0]["title"] == "Library Rain"


def test_parser_handles_markdown_fences():
    result = parse_response(MARKDOWN_WRAPPED)
    assert "recommendations" in result
    assert result["recommendations"][0]["genre"] == "lofi"


def test_parser_handles_json_with_preamble():
    result = parse_response(JSON_WITH_PREAMBLE)
    assert "recommendations" in result
    assert len(result["recommendations"]) == 1


def test_parser_extracts_conflict_warning():
    result = parse_response(CONFLICT_JSON)
    assert result["conflict_warning"] == "EDM and acoustic are contradictory preferences."


def test_parser_returns_parse_error_on_garbage():
    result = parse_response(MALFORMED)
    assert result.get("parse_error") is True
    assert result["recommendations"] == []


def test_parser_never_raises():
    for bad_input in ["", "   ", "{broken json", "[]", "null"]:
        result = parse_response(bad_input)
        assert isinstance(result, dict), f"Parser raised or returned non-dict for: {bad_input!r}"


# ---------------------------------------------------------------------------
# Memory tests
# ---------------------------------------------------------------------------

def test_memory_starts_empty():
    mem = ConversationMemory()
    assert mem.is_empty()
    assert mem.get_history() == []


def test_memory_add_user_message():
    mem = ConversationMemory()
    mem.add_user("I want chill music")
    assert not mem.is_empty()
    assert mem.get_history()[0]["role"] == "user"
    assert mem.get_history()[0]["text"] == "I want chill music"


def test_memory_add_assistant_message():
    mem = ConversationMemory()
    mem.add_assistant('{"recommendations": []}')
    history = mem.get_history()
    assert history[0]["role"] == "model"


def test_memory_preserves_turn_order():
    mem = ConversationMemory()
    mem.add_user("first")
    mem.add_assistant("response")
    mem.add_user("second")
    history = mem.get_history()
    assert history[0]["text"] == "first"
    assert history[1]["text"] == "response"
    assert history[2]["text"] == "second"


def test_memory_get_history_returns_copy():
    mem = ConversationMemory()
    mem.add_user("hello")
    h1 = mem.get_history()
    h1.append({"role": "user", "text": "injected"})
    assert len(mem.get_history()) == 1  # original unaffected


def test_memory_clear():
    mem = ConversationMemory()
    mem.add_user("hello")
    mem.add_assistant("hi")
    mem.clear()
    assert mem.is_empty()
    assert mem.get_history() == []
