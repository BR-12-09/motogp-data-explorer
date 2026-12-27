"""Shared configuration for one season of the premier class."""
import json
from pathlib import Path
import scrapy

API = "https://api.pulselive.motogp.com/motogp/v1"


def premier(name):
    return str(name).replace("™", "").strip().casefold() in {"motogp", "500cc"}


class SeasonSpider(scrapy.Spider):
    allowed_domains = ["api.pulselive.motogp.com"]

    def __init__(self, year=2025, folder=".", **kwargs):
        super().__init__(**kwargs)
        self.year = int(year)
        self.folder = Path(folder)

    def read(self, name):
        return json.loads((self.folder / f"{name}.json").read_text(encoding="utf-8"))
