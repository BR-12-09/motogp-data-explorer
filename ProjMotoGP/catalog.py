"""Small season snapshots shared by Flask, MongoDB and Elasticsearch."""
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "sample" / "grid-2025.json"


def tokens(text):
    folded = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(c for c in folded if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", plain)


def search_text(rider):
    return " ".join(tokens(f"{rider['name']} {rider['surname']} {rider.get('number') or ''}"))


def local_matches(riders, query):
    wanted = tokens(query)
    if not wanted:
        return []
    return [r for r in riders if all(
        any(word.startswith(term) for word in search_text(r).split()) for term in wanted
    )]


def prepare(year, riders, teams):
    by_id = {team["id"]: team for team in teams}
    active = {rider["team_id"] for rider in riders}
    if not riders or not active.issubset(by_id):
        raise ValueError("Empty roster or unknown team. The previous edition is unchanged.")
    if len({r["id"] for r in riders}) != len(riders):
        raise ValueError("Duplicate rider identifier.")
    if any(not r.get("surname") or not r.get("name") for r in riders):
        raise ValueError("A rider is missing a name.")
    # The official 2025 roster is a known reference for this course project.
    if year == 2025 and (len(riders), len(active)) != (22, 11):
        raise ValueError(f"Incomplete 2025 roster: {len(riders)} riders, {len(active)} teams.")
    selected = [{k: by_id[i][k] for k in ("id", "name", "constructor_name")} for i in active]
    return {
        "year": year,
        "teams": sorted(selected, key=lambda t: t["name"]),
        "riders": sorted(riders, key=lambda r: (int(r.get("number") or 999), r["surname"])),
    }


def demo():
    data = json.loads(DEMO.read_text(encoding="utf-8"))
    return prepare(data["year"], data["riders"], data["teams"])
