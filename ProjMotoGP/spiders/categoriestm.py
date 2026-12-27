import scrapy

from . import API
from .categories import CategoriesSpider


class CategoriesTMSpider(CategoriesSpider):
    name = "categoriestm"

    async def start(self):
        season = self.read("seasons")[0]
        yield scrapy.Request(f"{API}/results/categories?seasonUuid={season['id']}")
