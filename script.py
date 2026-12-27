"""Check the two local services before a network import."""
from ProjMotoGP.storage import clients


if __name__ == "__main__":
    mongo, es = clients()
    with mongo, es:
        mongo.admin.command("ping")
        print("MongoDB OK")
        if not es.ping():
            raise SystemExit("Elasticsearch unavailable")
        print("Elasticsearch OK")
