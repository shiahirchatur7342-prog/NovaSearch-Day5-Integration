import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from crawler import fetch_page
from document_store import DocumentStore
from extractor import extract_content
from query_processor import process_query
from search_engine import search_documents


HTML = """<html><head><title>Mars Research</title></head>
<body><h1>Planet Mars</h1><p>NASA studies the geology of Mars.</p>
<a href="/missions">Mars missions</a></body></html>"""


class PipelineIntegrationTests(unittest.TestCase):
    @patch("crawler.requests.get")
    def test_crawl_extract_store_query_search_pipeline(self, mock_get):
        mock_get.return_value = Mock(status_code=200, text=HTML)

        with tempfile.TemporaryDirectory() as temp_dir:
            store = DocumentStore(Path(temp_dir) / "documents.json")

            html = fetch_page("https://example.com")
            self.assertEqual(html, HTML)

            extracted = extract_content(html, base_url="https://example.com")
            document = store.add_document("https://example.com", extracted)

            processed_query = process_query("Mars")
            results = search_documents(processed_query, store.get_all_documents())

            self.assertTrue(processed_query["valid"])
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["document_id"], document["document_id"])
            self.assertEqual(results[0]["title"], "Mars Research")
            self.assertEqual(document["content"]["links"], ["https://example.com/missions"])


if __name__ == "__main__":
    unittest.main()
