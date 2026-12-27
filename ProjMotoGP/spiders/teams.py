import scrapy

from ..items import Team
from . import API, SeasonSpider


class TeamsSpider(SeasonSpider):
    name = "teams"

    async def start(self):
        category = self.read("categories")[0]
        yield scrapy.Request(f"{API}/teams?categoryUuid={category['id']}&seasonYear={self.year}")

    def parse(self, response):
        for team in response.json():
            riders = [r["id"] for r in team.get("riders") or [] if r.get("id")]
            if not team.get("id") or not riders:
                continue
            yield Team(
                id=team["id"], name=team["name"].strip(),
                constructor_name=(team.get("constructor") or {}).get("name") or "—",
                riders_team={str(self.year): sorted(set(riders))},
            )
