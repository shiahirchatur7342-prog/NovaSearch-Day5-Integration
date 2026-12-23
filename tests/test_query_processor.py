import unittest

from query_processor import (
    validate_query,
    clean_query,
    normalize_query,
    tokenize_query,
    remove_stopwords,
    process_query,
)


class QueryProcessorTests(unittest.TestCase):
    def test_validation(self):
        self.assertTrue(validate_query("python")[0])
        self.assertFalse(validate_query("")[0])
        self.assertFalse(validate_query("   ")[0])
        self.assertFalse(validate_query(None)[0])
        self.assertFalse(validate_query("a" * 201)[0])

    def test_cleaning(self):
        cleaned = clean_query("Python!!! Search?_")
        self.assertNotIn("!", cleaned)
        self.assertNotIn("?", cleaned)
        self.assertNotIn("_", cleaned)

    def test_normalization(self):
        self.assertEqual(normalize_query("  HELLO    WORLD  "), "hello world")

    def test_tokenization(self):
        self.assertEqual(
            tokenize_query("learn python programming"),
            ["learn", "python", "programming"],
        )

    def test_stopword_removal(self):
        self.assertEqual(
            remove_stopwords(["how", "to", "learn", "python"]),
            ["learn", "python"],
        )

    def test_complete_processing(self):
        result = process_query("  HOW TO Learn PYTHON???  ")
        self.assertTrue(result["valid"])
        self.assertEqual(result["processed_query"], "learn python")
        self.assertEqual(result["filtered_tokens"], ["learn", "python"])

    def test_unicode_normalization(self):
        result = process_query("ＰＹＴＨＯＮ")
        self.assertTrue(result["valid"])
        self.assertEqual(result["processed_query"], "python")

    def test_stopwords_only(self):
        result = process_query("the is are")
        self.assertFalse(result["valid"])
        self.assertEqual(result["processed_query"], "")

    def test_hindi_query_is_preserved(self):
        result = process_query("भारत का मंगल ग्रह")
        self.assertTrue(result["valid"])
        self.assertIn("भारत", result["filtered_tokens"])


if __name__ == "__main__":
    unittest.main()
