import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


@unittest.skipUnless(importlib.util.find_spec("flask"), "Flask is installed from requirements.txt to run app tests")
class FlaskAppIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        cls.app_module = app_module
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.app_module.store = cls.app_module.DocumentStore(
            Path(cls.temp_dir.name) / "documents.json"
        )
        cls.app_module.app.config.update(TESTING=True)
        cls.client = cls.app_module.app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls.temp_dir.cleanup()

    def test_homepage_searches_stored_documents(self):
        self.app_module.store.add_document(
            "https://example.com/mars",
            {
                "title": "Mars Research",
                "headings": ["Planet Mars"],
                "paragraphs": ["NASA studies the geology of Mars."],
                "links": [],
            },
        )

        response = self.client.post("/", data={"search": "Mars"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Mars Research", response.data)
        self.assertIn(b"NASA studies the geology of Mars", response.data)

    @patch("app.fetch_page", return_value="<html><head><title>Test</title></head><body><p>Indexed text.</p></body></html>")
    @patch("app.is_safe_url", return_value=True)
    def test_crawl_route_stores_page(self, _safe_url, _fetch_page):
        response = self.client.post("/crawl", data={"url": "https://example.com"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"crawled and indexed successfully", response.data)
        self.assertEqual(len(self.app_module.store.get_all_documents()), 1)


if __name__ == "__main__":
    unittest.main()
