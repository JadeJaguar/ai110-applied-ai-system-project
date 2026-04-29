"""
Offline evaluation harness for VibeFinder 2.0.
Run with: python -m eval.harness
"""
import json
import time
from pathlib import Path

from src.agent import get_recommendations
from src.logger import get_logger

logger = get_logger("eval")

REPORT_PATH = Path(__file__).parent / "report.json"

TEST_PROFILES = [
    {
        "name": "High-Energy Pop",
        "query": "I want high energy pop music, something happy and upbeat to dance to",
        "expected_genres": ["pop", "hip-hop", "edm"],
        "expected_moods": ["happy", "hyped", "euphoric", "uplifting"],
        "min_energy": 0.75,
    },
    {
        "name": "Chill Lofi",
        "query": "I want chill lofi music for studying, something calm and acoustic",
        "expected_genres": ["lofi", "ambient", "folk", "classical"],
        "expected_moods": ["chill", "relaxed", "focused", "peaceful", "dreamy"],
        "max_energy": 0.55,
    },
    {
        "name": "Deep Intense Rock",
        "query": "I want deep, intense rock music, something aggressive and powerful",
        "expected_genres": ["rock", "metal"],
        "expected_moods": ["intense", "angry", "moody"],
        "min_energy": 0.80,
    },
    {
        "name": "Edge: Conflicting Preferences",
        "query": "I want sad and melancholic music but with very high energy above 0.90",
        "expected_genres": ["soul", "r&b", "blues"],
        "expected_moods": ["sad", "melancholic"],
        "expect_conflict_warning": True,
    },
    {
        "name": "Edge: Blues (single song in catalog)",
        "query": "I want slow, sad blues music with a soulful acoustic feel",
        "expected_genres": ["blues", "soul", "folk"],
        "expected_moods": ["sad", "melancholic", "moody"],
    },
    {
        "name": "Edge: EDM + Acoustic conflict",
        "query": "I want electronic EDM dance music that is also acoustic and unplugged",
        "expected_genres": ["edm"],
        "expect_conflict_warning": True,
    },
]


def score_result(result: dict, profile: dict) -> dict:
    recs = result.get("recommendations", [])
    if not recs:
        return {
            "score": 0,
            "genre_hits": 0,
            "mood_hits": 0,
            "conflict_detected": False,
            "notes": "No recommendations returned",
        }

    genre_hits = sum(
        1 for r in recs if r.get("genre", "").lower() in profile.get("expected_genres", [])
    )
    mood_hits = sum(
        1 for r in recs if r.get("mood", "").lower() in profile.get("expected_moods", [])
    )
    conflict_detected = bool(result.get("conflict_warning"))

    score = 0.0
    notes = []

    if profile.get("expected_genres"):
        genre_rate = genre_hits / len(recs)
        score += genre_rate * 50
        notes.append(f"genre hits: {genre_hits}/{len(recs)}")

    if profile.get("expected_moods"):
        mood_rate = mood_hits / len(recs)
        score += mood_rate * 30
        notes.append(f"mood hits: {mood_hits}/{len(recs)}")

    if profile.get("expect_conflict_warning"):
        if conflict_detected:
            score += 20
            notes.append("conflict correctly flagged ✓")
        else:
            notes.append("MISSED conflict warning ✗")
    else:
        score += 20  # no conflict expected and none raised
        notes.append("no conflict expected ✓")

    return {
        "score": round(score, 1),
        "genre_hits": genre_hits,
        "mood_hits": mood_hits,
        "conflict_detected": conflict_detected,
        "notes": " | ".join(notes),
    }


def run_eval() -> dict:
    logger.info("Evaluation harness started | profiles=%d", len(TEST_PROFILES))
    results = []

    for profile in TEST_PROFILES:
        print(f"\n{'='*60}")
        print(f"Profile: {profile['name']}")
        print(f"Query:   {profile['query']}")
        logger.info("Evaluating profile: %s", profile["name"])

        try:
            # Retry once on transient 503/rate-limit errors
            for attempt in range(2):
                try:
                    result, _ = get_recommendations(profile["query"], [])
                    break
                except Exception as exc:
                    if attempt == 0 and ("503" in str(exc) or "429" in str(exc)):
                        print(f"  Transient error, retrying in 10s... ({exc})")
                        time.sleep(10)
                    else:
                        raise
            scoring = score_result(result, profile)

            print(f"Score:   {scoring['score']}/100")
            print(f"Notes:   {scoring['notes']}")
            if result.get("conflict_warning"):
                print(f"Conflict warning: {result['conflict_warning']}")
            print("Recommendations:")
            for rec in result.get("recommendations", []):
                print(f"  {rec['rank']}. {rec['title']} — {rec['artist']} ({rec.get('genre')}, {rec.get('mood')})")

            results.append({
                "profile": profile["name"],
                "query": profile["query"],
                "score": scoring["score"],
                "genre_hits": scoring["genre_hits"],
                "mood_hits": scoring["mood_hits"],
                "conflict_detected": scoring["conflict_detected"],
                "notes": scoring["notes"],
                "recommendations": result.get("recommendations", []),
                "conflict_warning": result.get("conflict_warning"),
            })

        except Exception as exc:
            logger.error("Eval failed for %s: %s", profile["name"], exc)
            print(f"ERROR: {exc}")
            results.append({"profile": profile["name"], "score": 0, "error": str(exc)})

        time.sleep(4)  # avoid rate limits between profiles

    overall = sum(r["score"] for r in results) / len(results)
    report = {"overall_score": round(overall, 1), "profiles": results}

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"\n{'='*60}")
    print(f"OVERALL SCORE: {overall:.1f}/100")
    print(f"Report saved to {REPORT_PATH}")
    logger.info("Evaluation complete | overall=%.1f", overall)
    return report


if __name__ == "__main__":
    run_eval()
