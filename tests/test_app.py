"""Offline regression tests. No network or running services required."""
import unittest
from pathlib import Path

from app import create_app
from export_demo import render
from ProjMotoGP.catalog import demo, prepare


class ExplorerTests(unittest.TestCase):
    def setUp(self):
        self.data = demo()
        self.riders = self.data["riders"]
        self.teams = self.data["teams"]
        self.client = create_app(self.data).test_client()

    def find(self, query):
        response = self.client.get("/api/riders", query_string={"q": query})
        self.assertEqual(response.status_code, 200)
        return [r["name"] for r in response.json]

    def test_grid(self):
        self.assertEqual((len(self.riders), len(self.teams)), (22, 11))
        for team in self.teams:
            self.assertEqual(sum(r["team_id"] == team["id"] for r in self.riders), 2)
        for rider in self.riders:
            self.assertEqual(rider["season_team"]["2025"]["number"], rider["number"])
            self.assertLessEqual(max(map(int, rider["season_team"])), 2025)

    def test_pages(self):
        for path in ["/", "/riders", "/teams", "/recherche"]:
            self.assertEqual(self.client.get(path).status_code, 200)
        for rider in self.riders:
            page = self.client.get("/" + rider["id"])
            self.assertEqual(page.status_code, 200)
            self.assertIn(rider["surname"], page.get_data(as_text=True))
        self.assertEqual(self.client.get("/unknown-rider").status_code, 404)

    def test_normalization_and_prefixes(self):
        self.assertEqual(self.find("VINales"), ["Maverick Viñales"])
        self.assertEqual(self.find("márQ"), self.find("marq"))
        self.assertEqual(len(self.find("marq")), 2)
        self.assertEqual(self.find("fa qua"), ["Fabio Quartararo"])
        self.assertEqual(self.find("#93"), ["Marc Marquez"])

    def test_empty_and_unknown_queries(self):
        for q in ["", "  ", "*", "zzzzzz"]:
            self.assertEqual(self.find(q), [])

    def test_form_and_query(self):
        post = self.client.post("/recherche", data={"query": "qua"})
        get = self.client.get("/recherche?query=qua")
        self.assertEqual(get.data, post.data)
        self.assertIn(b"Fabio Quartararo", post.data)
        self.assertEqual(get.data.count(b'class="rider"'), 1)

    def test_search_text_is_escaped(self):
        html = self.client.get("/recherche", query_string={"query": "<b>abc</b>"}).data
        self.assertNotIn(b"<b>abc</b>", html)
        self.assertIn(b"&lt;b&gt;abc", html)

    def test_invalid_imports(self):
        for riders, teams in [
            ([], self.teams), (self.riders[1:], self.teams),
            (self.riders, self.teams[1:]), (self.riders + self.riders[:1], self.teams),
            ([dict(self.riders[0], surname="")] + self.riders[1:], self.teams),
        ]:
            with self.assertRaises(ValueError):
                prepare(2025, riders, teams)

    def test_export_is_current_and_self_contained(self):
        html = (Path(__file__).resolve().parents[1] / "docs/demo.html").read_text(encoding="utf-8")
        self.assertEqual(html, render())
        self.assertNotIn('src="/static/', html)
        self.assertNotIn('href="/', html)


if __name__ == "__main__":
    unittest.main()
