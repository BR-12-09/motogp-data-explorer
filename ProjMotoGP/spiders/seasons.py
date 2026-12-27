from ..items import Season
from . import API, SeasonSpider


class SeasonsSpider(SeasonSpider):
    name = "seasons"
    start_urls = [f"{API}/results/seasons"]

    def parse(self, response):
        for season in response.json():
            if season.get("year") == self.year:
                yield Season(id=season["id"], year=self.year, current=season.get("current"))
