import scrapy

from ..items import Rider
from . import API, SeasonSpider, premier


def rider_from_detail(data, year):
    """Use the team and race number of the requested year, even after a transfer."""
    history = {}
    for entry in data.get("career") or []:
        season = entry.get("season")
        team = entry.get("team") or {}
        if not str(season).isdigit() or int(season) > year or not team.get("id"):
            continue
        if not premier((entry.get("category") or {}).get("name")):
            continue
        official = entry.get("type") == "Official"
        if str(season) in history and not official:
            continue
        history[str(season)] = {
            "team_id": team["id"], "name": team.get("name") or "—",
            "team_type_driver": entry.get("type"), "number": entry.get("number"),
        }
    selected = history.get(str(year))
    if not selected or selected["team_type_driver"] != "Official":
        return None
    physical = data.get("physical_attributes") or {}
    return Rider(
        id=data["id"], legacy_id=data.get("legacy_id"),
        name=(data.get("name") or "").strip(), surname=(data.get("surname") or "").strip(),
        country=(data.get("country") or {}).get("name", "—"),
        number=selected["number"], team_id=selected["team_id"],
        birth_date=data.get("birth_date"), birth_city=data.get("birth_city"),
        taille=physical.get("height"), poids=physical.get("weight"),
        start_year=min(map(int, history)), season_team=history,
    )


def stats_for_category(stats, category_id):
    values = {}
    for key in ("world_championship_wins", "grand_prix_victories", "podiums", "poles", "all_races"):
        entries = (stats.get(key) or {}).get("categories") or []
        field = {"all_races": "races", "world_championship_wins": "world_champion_wins"}.get(key, key)
        values[field] = next((e.get("count") for e in entries
                              if (e.get("category") or {}).get("id") == category_id), None)
    return values


class RidersSpider(SeasonSpider):
    name = "riders"

    async def start(self):
        self.category = self.read("categoriestm")[0]["id"]
        ids = {identity for team in self.read("teams")
               for identity in team["riders_team"][str(self.year)]}
        for identity in sorted(ids):
            yield scrapy.Request(f"{API}/riders/{identity}", callback=self.parse)

    def parse(self, response):
        rider = rider_from_detail(response.json(), self.year)
        if rider is None:
            return
        if not rider.get("legacy_id"):
            yield rider
            return
        yield scrapy.Request(f"{API}/riders/{rider['legacy_id']}/stats",
                             callback=self.parse_rider_stats, errback=self.no_stats,
                             cb_kwargs={"rider": rider})

    def parse_rider_stats(self, response, rider):
        try:
            stats = response.json()
            if isinstance(stats, dict):
                rider.update(stats_for_category(stats, self.category))
        except (ValueError, AttributeError):
            self.logger.warning("Unreadable career statistics for %s", rider["id"])
        yield rider

    def no_stats(self, failure):
        self.logger.warning("Career statistics unavailable for %s", failure.request.url)
        yield failure.request.cb_kwargs["rider"]
