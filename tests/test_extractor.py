import unittest

from extractor import extract_content


class ExtractorTests(unittest.TestCase):
    def test_extracts_title_headings_paragraphs_and_links(self):
        html = """<!doctype html><html><head><title>NovaSearch Test Page</title></head>
        <body><h1>Main Heading</h1><h2>Sub Heading</h2>
        <p>First paragraph.</p><p>Second paragraph.</p>
        <script>ignore this text</script><a href="/about">About</a>
        <a href="https://example.org/page">External</a>
        <a href="javascript:void(0)">Bad link</a></body></html>"""
        result = extract_content(html, base_url="https://example.com/root/")
        self.assertEqual(result["title"], "NovaSearch Test Page")
        self.assertEqual(result["headings"], ["Main Heading", "Sub Heading"])
        self.assertEqual(result["paragraphs"], ["First paragraph.", "Second paragraph."])
        self.assertEqual(
            result["links"],
            ["https://example.com/about", "https://example.org/page"],
        )

    def test_rejects_empty_html(self):
        with self.assertRaises(ValueError):
            extract_content("")


if __name__ == "__main__":
    unittest.main()
