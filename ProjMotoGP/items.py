"""Fields emitted by the five stages of the MotoGP collector."""
import scrapy


class Rider(scrapy.Item):
    team_id = scrapy.Field()
    number = scrapy.Field()
    id = scrapy.Field()
    legacy_id = scrapy.Field()
    name = scrapy.Field()
    surname = scrapy.Field()
    country = scrapy.Field()
    birth_date = scrapy.Field()
    birth_city = scrapy.Field()
    taille = scrapy.Field()
    poids = scrapy.Field()
    start_year = scrapy.Field()
    season_team = scrapy.Field()
    world_champion_wins = scrapy.Field()
    grand_prix_victories = scrapy.Field()
    podiums = scrapy.Field()
    poles = scrapy.Field()
    races = scrapy.Field()


class Season(scrapy.Item):
    id = scrapy.Field()
    year = scrapy.Field()
    current = scrapy.Field()


class Categorie(scrapy.Item):
    id = scrapy.Field()
    name = scrapy.Field()


class Team(scrapy.Item):
    id = scrapy.Field()
    name = scrapy.Field()
    constructor_name = scrapy.Field()
    riders_team = scrapy.Field()
