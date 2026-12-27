"""Flask interface. Run without options for the included 2025 roster."""
import argparse

from flask import Flask, abort, jsonify, render_template, request

from ProjMotoGP.catalog import demo, local_matches

COUNTRIES = {"Spain": "Espagne", "Italy": "Italie", "France": "France", "Portugal": "Portugal",
             "Japan": "Japon", "Thailand": "Thaïlande", "South Africa": "Afrique du Sud",
             "Australia": "Australie"}


def create_app(data=None, search=None):
    app = Flask(__name__)
    grid = demo() if data is None else data
    riders = grid["riders"]
    teams = {t["id"]: t for t in grid["teams"]}
    by_id = {r["id"]: r for r in riders}
    app.jinja_env.globals.update(
        year=grid["year"], teams=teams, roster=riders, countries=COUNTRIES,
        constructors=len({team["constructor_name"] for team in teams.values()}),
        live=search is not None,
    )

    def find(query):
        if not query:
            return []
        if search is None:
            return local_matches(riders, query)
        try:
            return search(query)
        except Exception as exc:
            from elasticsearch import ApiError, TransportError
            if not isinstance(exc, (ApiError, TransportError, OSError)):
                raise
            app.logger.warning("Search service unavailable: %s", type(exc).__name__)
            abort(503, description="Recherche indisponible. Vérifiez le service Elasticsearch.")

    @app.get("/")
    def index():
        return render_template("acceuil.html", active="home")

    @app.get("/riders")
    def get_riders():
        return render_template("riders.html", active="riders")

    @app.get("/teams")
    def get_teams():
        return render_template("teams.html", active="teams")

    @app.route("/recherche", methods=["GET", "POST"])
    def get_recherche():
        query = request.values.get("query", "").strip()[:64]
        return render_template("recherche.html", active="search", results=find(query), query=query)

    @app.get("/api/riders")
    def suggestions():
        query = request.args.get("q", "").strip()[:64]
        return jsonify([{"id": r["id"], "name": f"{r['name']} {r['surname']}",
                         "number": r.get("number"), "team": teams[r["team_id"]]["name"]}
                        for r in find(query)[:8]])

    @app.get("/<rider_id>")
    def get_rider_details(rider_id):
        rider = by_id.get(rider_id)
        if not rider:
            abort(404, description="Ce pilote ne figure pas dans cette sélection.")
        return render_template("rider_details.html", active="riders", rider=rider)

    @app.errorhandler(404)
    @app.errorhandler(503)
    def unavailable(error):
        if request.path.startswith("/api/"):
            return jsonify(error=error.description), error.code
        return render_template("error.html", active="", error=error), error.code

    return app


app = create_app()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Read the imported season from MongoDB.")
    parser.add_argument("--year", type=int, default=2025)
    options = parser.parse_args()
    if options.live:
        from ProjMotoGP.storage import clients, matches
        mongo, es = clients()
        with mongo, es:
            grid = mongo.ProjMotoGP.grids.find_one({"_id": options.year})
            if not grid:
                parser.error(f"First run python -m ProjMotoGP.refresh --year {options.year}")
            site = create_app(grid, lambda query: matches(es, grid, query))
            site.run(host="127.0.0.1", debug=False)
    elif options.year == 2025:
        app.run(host="127.0.0.1", debug=False)
    else:
        parser.error("The included sample covers 2025. Other seasons require --live.")
