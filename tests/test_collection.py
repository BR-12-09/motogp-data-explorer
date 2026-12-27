"""Check source changes and remote-service handling using local fixtures."""
from importlib.util import find_spec
import unittest

from app import create_app


@unittest.skipUnless(find_spec("scrapy"), "Requires requirements-full.txt")
class CollectionTests(unittest.TestCase):
    def test_premier_class(self):
        from ProjMotoGP.spiders import premier
        self.assertTrue(premier(" MotoGP™ "))
        self.assertTrue(premier("MotoGP"))
        self.assertFalse(premier("Moto2™"))
        self.assertFalse(premier(None))

    def test_historical_team_and_number(self):
        from ProjMotoGP.spiders.riders import rider_from_detail
        original = {"category": {"name": "MotoGP™"}, "season": 2025,
                    "type": "Official", "team": {"id": "red"}, "number": 20}
        other = dict(original, team={"id": "blue"}, season=2026, number=1)
        reserve = dict(original, type="Substitute", team={"id": "green"})
        data = {"id": "test", "career": [other, original, reserve]}
        rider = rider_from_detail(data, 2025)
        self.assertEqual(rider["team_id"], "red")
        self.assertEqual(rider["number"], 20)
        self.assertNotIn("2026", rider["season_team"])
        self.assertIsNone(rider_from_detail({"career": [reserve]}, 2025))

    def test_statistics_match_category_and_preserve_missing_values(self):
        from ProjMotoGP.spiders.riders import stats_for_category
        stats = {"all_races": {"categories": [{"category": {"id": "junior"}, "count": 24},
                                              {"category": {"id": "gp"}, "count": 10}]}}
        result = stats_for_category(stats, "gp")
        self.assertEqual(result["races"], 10)
        self.assertIsNone(result["podiums"])


@unittest.skipUnless(find_spec("elasticsearch"), "Requires requirements-full.txt")
class DatabaseTests(unittest.TestCase):
    def test_failed_search_does_not_break_browsing(self):
        def offline(_):
            raise OSError("unreachable")
        site = create_app(search=offline)
        with self.assertLogs(site.logger, "WARNING"):
            client = site.test_client()
            self.assertEqual(client.get("/api/riders?q=vi").status_code, 503)
            self.assertEqual(client.get("/recherche?query=vi").status_code, 503)
            self.assertEqual(client.get("/riders").status_code, 200)

    def test_failed_bulk_does_not_replace_mongo_document(self):
        from unittest.mock import Mock, patch
        from ProjMotoGP.storage import publish
        from ProjMotoGP.catalog import demo
        mongo = Mock()
        with patch("ProjMotoGP.storage.helpers.bulk", side_effect=OSError):
            with self.assertRaises(OSError):
                publish(mongo, Mock(), demo())
        mongo.ProjMotoGP.grids.replace_one.assert_not_called()


if __name__ == "__main__":
    unittest.main()
