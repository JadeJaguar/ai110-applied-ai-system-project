import csv
from pathlib import Path

DATA_PATH = Path(__file__).parent.parent / "data" / "songs.csv"


def load_catalog() -> list[dict]:
    songs = []
    with open(DATA_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append({
                "id":           int(row["id"]),
                "title":        row["title"],
                "artist":       row["artist"],
                "genre":        row["genre"],
                "mood":         row["mood"],
                "energy":       float(row["energy"]),
                "tempo_bpm":    float(row["tempo_bpm"]),
                "valence":      float(row["valence"]),
                "danceability": float(row["danceability"]),
                "acousticness": float(row["acousticness"]),
            })
    return songs


def format_catalog(songs: list[dict]) -> str:
    header = f"{'#':<3} {'Title':<26} {'Artist':<20} {'Genre':<12} {'Mood':<13} {'Energy':>7} {'Acoustic':>9}"
    divider = "-" * len(header)
    lines = [header, divider]
    for s in songs:
        lines.append(
            f"{s['id']:<3} {s['title']:<26} {s['artist']:<20} "
            f"{s['genre']:<12} {s['mood']:<13} {s['energy']:>7.2f} {s['acousticness']:>9.2f}"
        )
    return "\n".join(lines)


def get_catalog_context() -> tuple[list[dict], str]:
    songs = load_catalog()
    return songs, format_catalog(songs)
