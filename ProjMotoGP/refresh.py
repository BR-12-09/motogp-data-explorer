"""Run five Scrapy stages in isolation, then publish the validated season."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from .catalog import ROOT, prepare

STAGES = ("seasons", "categories", "categoriestm", "teams", "riders")


def load(folder, stage):
    path = folder / f"{stage}.json"
    records = json.loads(path.read_text(encoding="utf-8"))
    if not records or (stage in STAGES[:3] and len(records) != 1):
        raise ValueError(f"Unexpected {stage} response. Check the season and the API.")
    return records


def collect(year, folder):
    for stage in STAGES:
        target = folder / f"{stage}.json"
        command = [
            sys.executable, "-m", "scrapy", "crawl", stage,
            "-a", f"year={year}", "-a", f"folder={folder}", "-O", str(target),
            "-s", f"STATS_FILE={folder / (stage + '.stats')}",
        ]
        subprocess.run(command, cwd=ROOT, check=True)
        stats = json.loads((folder / (stage + ".stats")).read_text(encoding="utf-8"))
        if stats["failed"]:
            raise RuntimeError(f"{stage} did not complete successfully. Previous data preserved.")
        records = load(folder, stage)
        print(f"{stage}: {len(records)}", flush=True)
    return prepare(year, load(folder, "riders"), load(folder, "teams"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2025)
    parser.add_argument("--collect-only", action="store_true", help="Skip MongoDB and Elasticsearch.")
    args = parser.parse_args()
    if not 2000 <= args.year <= date.today().year:
        parser.error("Choose a season from 2000 through the current year.")
    directory = ROOT / "data"
    directory.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        folder = Path(tmp)
        data = collect(args.year, folder)
        saved = folder / "grid.json"
        saved.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        if not args.collect_only:
            from .storage import clients, publish
            mongo, es = clients()
            with mongo, es:
                publish(mongo, es, data)
        saved.replace(directory / f"grid-{args.year}.json")
    print(f"Season {args.year}: {len(data['riders'])} riders and {len(data['teams'])} teams.")


if __name__ == "__main__":
    main()
