# NovaSearch — Integration Report (v1)

## What was integrated

The uploaded project had a working crawler fetch function, HTML title/heading/paragraph extraction, JSON document storage, a query processor, and a Flask homepage. However, the homepage query path only looked up five hard-coded website aliases; it did not search the crawled documents.

This integration adds the missing bridge from processed queries to stored webpage content.

## Final data flow

### Crawl and index

`/crawl` → URL check → `crawler.fetch_page()` → `extractor.extract_content()` → `DocumentStore.add_document()` → `data/documents.json`

### Search stored pages

Homepage form → `process_query()` → `search_documents()` → `DocumentStore.get_all_documents()` → ranked result cards in `templates/index.html`

## Files changed or added

- `search_engine.py` (new): Unicode-aware keyword matching, weighted title/heading/body/URL scores, matched terms and snippets.
- `app.py`: homepage now searches stored documents; crawl route now passes the page URL to the extractor so relative links can be resolved.
- `extractor.py`: extracts title, headings, paragraphs and deduplicated HTTP(S) links; removes script/style/noscript/template contents before extraction.
- `document_store.py`: stores links, combined searchable text and fetch timestamp while retaining the prior document shape fields.
- `query_processor.py`: preserves Unicode combining marks so Hindi words do not lose matras during cleaning.
- `templates/index.html`: displays ranked stored-page results and removes the accidental duplicated second copy of the HTML document.
- `tests/`: replaces side-effecting manual test scripts with offline automated tests, including the crawl → extract → store → query → search pipeline.
- `README.md`: setup, architecture and current limitations.

## Test status in this environment

- Python syntax compilation: passed.
- Jinja template parsing: passed.
- Offline automated suite: 22 passed, 2 skipped.
- The two skipped tests exercise Flask routes. Flask is listed in `requirements.txt`, but it is not installed in the environment used to inspect this ZIP, so those route tests could not run here.
- Tests use mocked HTTP responses; no external website was contacted during the automated test run.

## How to run locally

1. Install dependencies: `python -m pip install -r requirements.txt`
2. Run tests: `python -m unittest discover -s tests -v`
3. Start the site from the project root: `python app.py`
4. Visit `/crawl` and crawl a public page.
5. Return to the homepage and search for a word that appears in that page's title, headings or paragraphs.

## Scope and limitations

- This version searches only the documents already stored locally. It is not a full-web search engine.
- Ranking is a simple weighted prototype, not production BM25, PageRank or semantic ranking.
- The crawler fetches one submitted page at a time; it does not recursively crawl discovered links.
- JSON storage is suitable for a small prototype, not concurrent or large-scale production traffic.
- Hindi text is preserved and searchable at the token level, but there is no Hindi stemming, spell correction or Hindi stopword model yet.
- The URL check is a basic prototype safeguard, not a complete production-grade SSRF defense. Do not expose this URL-fetching development app as a public service without further security work.
