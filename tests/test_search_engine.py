import unittest

from query_processor import process_query
from search_engine import search_documents


class SearchEngineTests(unittest.TestCase):
    def setUp(self):
        self.documents = [
            {
                "document_id": "one",
                "url": "https://example.com/python",
                "title": "Python Programming Guide",
                "content": {
                    "headings": ["Getting started with Python"],
                    "paragraphs": ["Python is useful for automation."],
                    "text": "Getting started with Python Python is useful for automation.",
                },
            },
            {
                "document_id": "two",
                "url": "https://example.com/ai",
                "title": "Artificial Intelligence",
                "content": {
                    "headings": ["Machine learning"],
                    "paragraphs": ["AI systems can help analyse information."],
                    "text": "Machine learning AI systems can help analyse information.",
                },
            },
        ]

    def test_finds_and_ranks_document(self):
        results = search_documents(process_query("python"), self.documents)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["document_id"], "one")
        self.assertGreater(results[0]["score"], 0)
        self.assertIn("python", results[0]["matched_terms"])

    def test_title_match_ranks_above_body_only_match(self):
        docs = [
            {
                "document_id": "three",
                "url": "https://example.com/other",
                "title": "General Guide",
                "content": {"headings": [], "paragraphs": ["Python is mentioned here."], "text": "Python is mentioned here."},
            },
            self.documents[0],
        ]
        results = search_documents(process_query("python"), docs)
        self.assertEqual(results[0]["document_id"], "one")

    def test_handles_hindi_terms(self):
        docs = [{
            "document_id": "hindi",
            "url": "https://example.in/space",
            "title": "अंतरिक्ष अनुसंधान",
            "content": {"headings": ["मंगल ग्रह"], "paragraphs": ["भारत का अंतरिक्ष कार्यक्रम"], "text": "मंगल ग्रह भारत का अंतरिक्ष कार्यक्रम"},
        }]
        results = search_documents(process_query("मंगल ग्रह"), docs)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["document_id"], "hindi")

    def test_invalid_query_returns_no_results(self):
        self.assertEqual(search_documents(process_query("the is are"), self.documents), [])

    def test_limit_must_be_positive(self):
        with self.assertRaises(ValueError):
            search_documents(process_query("python"), self.documents, limit=0)


if __name__ == "__main__":
    unittest.main()
