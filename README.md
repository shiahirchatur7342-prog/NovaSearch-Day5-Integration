# NovaSearch — Day 5 Integration

This version connects the existing crawler, extractor, JSON document store and query processor to a new keyword search/ranking module.

## Architecture

### Data collection

`crawler.fetch_page(url)` → `extractor.extract_content(html, base_url=url)` → `DocumentStore.add_document(url, extracted)`

### Search

Homepage query → `query_processor.process_query(query)` → `search_engine.search_documents(processed_query, store.get_all_documents())` → ranked results in `templates/index.html`

## Project files

- `crawler.py`: fetches one page and supports the existing multi-URL helper.
- `extractor.py`: extracts title, headings, paragraphs and HTTP(S) links.
- `document_store.py`: stores extracted documents in `data/documents.json`.
- `query_processor.py`: validates, cleans, normalizes and tokenizes a query.
- `search_engine.py`: searches stored documents and ranks title, heading, body and URL matches.
- `app.py`: Flask routes for homepage search, crawling, document listing and deletion.
- `tests/`: offline unit and pipeline integration tests.

## Setup

Use Python 3.10 or newer, then install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application from the project root:

```bash
python app.py
```

Open the local address printed by Flask. Visit `/crawl` to submit a public webpage URL, then return to the homepage and search text that appears in the crawled page's title, headings or paragraphs.

## Run offline tests

```bash
python -m unittest discover -s tests -v
```

The tests mock network requests. They do not need live internet access.

## Current limitations

- Search is a local keyword search over pages already crawled and stored; this is not a full-web search index.
- Ranking is a transparent, introductory weighted scoring algorithm, not production-grade BM25 or PageRank.
- The JSON store is suitable for a small prototype; concurrent writes and large document collections need a database.
- Query processing preserves Unicode, including Hindi text, but there is no Hindi stemming, spelling correction or language-specific stopword model yet.
- The crawler fetches individual pages. It does not yet recursively follow discovered links or enforce crawl-depth/domain policies.
- The URL safety check in the Flask form is a prototype safeguard, not a complete production SSRF defense. Do not expose this development crawler as a public URL-fetching service.
