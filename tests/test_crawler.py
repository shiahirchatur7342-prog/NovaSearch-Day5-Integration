import unittest
from unittest.mock import Mock, patch

import requests

from crawler import fetch_page, crawl_pages


class CrawlerTests(unittest.TestCase):
    @patch("crawler.requests.get")
    def test_fetch_page_success(self, mock_get):
        mock_get.return_value = Mock(status_code=200, text="<html>ok</html>")
        self.assertEqual(fetch_page("https://example.com"), "<html>ok</html>")
        mock_get.assert_called_once()

    @patch("crawler.requests.get")
    def test_fetch_page_http_error(self, mock_get):
        mock_get.return_value = Mock(status_code=404, text="not found")
        self.assertIsNone(fetch_page("https://example.com/missing"))

    @patch("crawler.requests.get", side_effect=requests.exceptions.Timeout)
    def test_fetch_page_timeout(self, _mock_get):
        self.assertIsNone(fetch_page("https://example.com"))

    @patch("crawler.fetch_page", side_effect=["<html>one</html>", None])
    @patch("crawler.time.sleep")
    def test_crawl_pages_collects_success_and_failure(self, _sleep, mock_fetch):
        result = crawl_pages(["https://one.example", "https://two.example"])
        self.assertEqual(result["https://one.example"], "<html>one</html>")
        self.assertIsNone(result["https://two.example"])
        self.assertEqual(mock_fetch.call_count, 2)


if __name__ == "__main__":
    unittest.main()
