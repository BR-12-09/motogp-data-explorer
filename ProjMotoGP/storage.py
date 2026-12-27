"""Store a complete season in MongoDB after indexing its riders."""
import hashlib
import json
import os

from elasticsearch import Elasticsearch, helpers
from pymongo import MongoClient

from .catalog import search_text, tokens

INDEX = "motogp-riders-v1"


def clients():
    mongo = MongoClient(os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017"),
                        serverSelectionTimeoutMS=4000)
    es = Elasticsearch(os.getenv("ELASTIC_URL", "http://127.0.0.1:9200"),
                       request_timeout=5, max_retries=1)
    return mongo, es


def publish(mongo, es, data):
    # Same input, same ids. Readers keep the last complete season if indexing fails.
    blob = json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    version = hashlib.sha256(blob).hexdigest()
    if not es.indices.exists(index=INDEX):
        es.indices.create(index=INDEX, settings={"number_of_replicas": 0}, mappings={
            "properties": {"edition": {"type": "keyword"}, "words": {"type": "text"},
                           "rider": {"type": "keyword"}}
        })
    actions = [{
        "_index": INDEX, "_id": f"{version}-{r['id']}",
        "_source": {"edition": version, "rider": r["id"], "words": search_text(r)},
    } for r in data["riders"]]
    helpers.bulk(es, actions, refresh="wait_for")
    mongo.ProjMotoGP.grids.replace_one(
        {"_id": data["year"]}, {**data, "edition": version}, upsert=True
    )


def matches(es, data, text):
    terms = tokens(text)
    if not terms:
        return []
    filters = [{"term": {"edition": data["edition"]}}]
    filters.extend({"prefix": {"words": term}} for term in terms)
    hits = es.search(index=INDEX, query={"bool": {"filter": filters}},
                     size=len(data["riders"]))["hits"]["hits"]
    ids = {hit["_source"]["rider"] for hit in hits}
    return [r for r in data["riders"] if r["id"] in ids]
