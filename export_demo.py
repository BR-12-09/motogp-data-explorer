"""Generate the self-contained demo from the real Flask views and sample data."""
import json
from pathlib import Path

from app import app

ROOT = Path(__file__).resolve().parent


def render():
    client = app.test_client()

    def page(path):
        response = client.get(path)
        if response.status_code != 200:
            raise RuntimeError(f"Unable to render {path}: {response.status_code}")
        html = response.get_data(as_text=True)
        return html.replace('href="/', 'href="#/').replace('action="/recherche"', 'action="#/recherche"')

    teams = app.jinja_env.globals["teams"]
    riders = [{"id": r["id"], "name": f"{r['name']} {r['surname']}", "number": r["number"],
               "team": teams[r["team_id"]]["name"]} for r in app.jinja_env.globals["roster"]]
    routes = ["/", "/riders", "/teams", "/recherche"] + ["/" + r["id"] for r in riders]
    pages = {path: page(path).split("<main>")[1].split("</main>")[0] for path in routes}
    data = json.dumps({"pages": pages, "riders": riders}, ensure_ascii=False).replace("<", "\\u003c")
    css = (ROOT / "static/style.css").read_text(encoding="utf-8")
    js = (ROOT / "static/search.js").read_text(encoding="utf-8")
    html = page("/").replace('<link rel="stylesheet" href="#/static/style.css">', f"<style>{css}</style>")
    return html.replace('<script src="/static/search.js"></script>',
                        f"<script>window.staticGrid = {data};\n{js}</script>")


if __name__ == "__main__":
    target = ROOT / "docs/demo.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(render(), encoding="utf-8")
    print(f"Generated {target.name} from the bundled roster.")
