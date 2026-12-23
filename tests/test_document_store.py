import tempfile
import unittest
from pathlib import Path

from document_store import DocumentStore


class DocumentStoreTests(unittest.TestCase):

    def test_crud_and_extended_document_schema(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            store = DocumentStore(
                Path(temp_dir) / "documents.json"
            )

            source = {
                "title": "Test title",
                "headings": ["Heading"],
                "paragraphs": ["Paragraph"],
                "links": ["https://example.com/more"],
            }

            doc = store.add_document(
                "https://example.com",
                source
            )

            doc_id = doc["document_id"]

            self.assertEqual(
                doc["url"],
                "https://example.com/"
            )

            self.assertEqual(
                doc["content"]["text"],
                "Heading Paragraph"
            )

            self.assertEqual(
                doc["content"]["links"],
                ["https://example.com/more"]
            )

            self.assertTrue(doc["fetched_at"])

            self.assertEqual(
                store.get_document(doc_id)["title"],
                "Test title"
            )

            self.assertTrue(
                store.update_document(
                    doc_id,
                    {"title": "Updated title"}
                )
            )

            self.assertEqual(
                store.get_document(doc_id)["title"],
                "Updated title"
            )

            self.assertEqual(
                len(store.get_all_documents()),
                1
            )

            self.assertTrue(store.delete_document(doc_id))

            self.assertIsNone(
                store.get_document(doc_id)
            )

            self.assertFalse(
                store.delete_document("missing-id")
            )

    def test_duplicate_url_updates_existing_document(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            store = DocumentStore(
                Path(temp_dir) / "documents.json"
            )

            first = store.add_document(
                "https://example.com/",
                {
                    "title": "First Version",
                    "headings": [],
                    "paragraphs": ["Old content"]
                }
            )

            second = store.add_document(
                "https://EXAMPLE.com/#section",
                {
                    "title": "Updated Version",
                    "headings": [],
                    "paragraphs": ["New content"]
                }
            )

            self.assertEqual(
                first["document_id"],
                second["document_id"]
            )

            self.assertEqual(
                len(store.get_all_documents()),
                1
            )

            self.assertEqual(
                store.get_document(
                    first["document_id"]
                )["title"],
                "Updated Version"
            )


if __name__ == "__main__":
    unittest.main()