import scrapy

from ..items import Categorie
from . import API, SeasonSpider, premier


class CategoriesSpider(SeasonSpider):
    name = "categories"

    async def start(self):
        yield scrapy.Request(f"{API}/categories?seasonYear={self.year}")

    def parse(self, response):
        for category in response.json():
            if premier(category.get("name")):
                yield Categorie(id=category["id"], name=category["name"])
