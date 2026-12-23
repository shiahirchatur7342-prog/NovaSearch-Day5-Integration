"""Keyword search and relevance ranking for stored NovaSearch documents."""

import re
import unicodedata


def _tokens(text):
    """Return Unicode-aware, case-insensitive terms, including Hindi marks."""
    tokens = []
    current = []

    for character in str(text or "").casefold():
        category = unicodedata.category(character)
        if category[0] in {"L", "M", "N"}:
            current.append(character)
        elif current:
            tokens.append("".join(current))
            current = []

    if current:
        tokens.append("".join(current))

    return tokens


def _document_fields(document):
    """Read both the current and legacy DocumentStore shapes."""
    content = document.get("content", {})

    if isinstance(content, dict):
        headings = content.get("headings", []) or []
        paragraphs = content.get("paragraphs", []) or []
        body_text = content.get("text", "") or ""
    elif isinstance(content, str):
        headings = []
        paragraphs = [content]
        body_text = content
    else:
        headings = []
        paragraphs = []
        body_text = ""

    # Older documents may not have the combined text field.
    if not body_text:
        body_text = " ".join(str(part) for part in headings + paragraphs)

    return {
        "title": str(document.get("title", "") or ""),
        "headings": " ".join(str(item) for item in headings),
        "body": body_text,
        "url": str(document.get("url", "") or ""),
    }


def _make_snippet(fields, matched_terms, max_length=240):
    """Choose a paragraph containing a matched term, then shorten it."""
    text = fields["body"].strip() or fields["headings"].strip() or fields["title"].strip()
    if not text:
        return ""

    candidates = re.split(r"(?<=[.!?।])\s+", text)
    for candidate in candidates:
        candidate_tokens = set(_tokens(candidate))
        if candidate_tokens.intersection(matched_terms):
            text = candidate.strip()
            break

    if len(text) > max_length:
        text = text[: max_length - 1].rsplit(" ", 1)[0] + "…"
    return text


def search_documents(processed_query, documents, limit=10):
    """Search stored documents using a processed query and weighted ranking.

    Args:
        processed_query: Result dictionary returned by query_processor.process_query.
        documents: Iterable of DocumentStore document dictionaries.
        limit: Maximum number of ranked matches to return.

    Results contain document_id, title, url, snippet, score and matched_terms.
    """
    if not isinstance(processed_query, dict) or not processed_query.get("valid"):
        return []

    query_terms = processed_query.get("filtered_tokens") or _tokens(
        processed_query.get("processed_query", "")
    )
    query_terms = [str(term).casefold() for term in query_terms if str(term).strip()]
    if not query_terms:
        return []

    if not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")

    ranked = []
    phrase = " ".join(query_terms)

    for document in documents or []:
        if not isinstance(document, dict):
            continue

        fields = _document_fields(document)
        title_tokens = _tokens(fields["title"])
        heading_tokens = _tokens(fields["headings"])
        body_tokens = _tokens(fields["body"])
        url_tokens = _tokens(fields["url"])

        matched = []
        score = 0.0

        for term in dict.fromkeys(query_terms):
            title_hits = title_tokens.count(term)
            heading_hits = heading_tokens.count(term)
            body_hits = body_tokens.count(term)
            url_hits = url_tokens.count(term)

            if title_hits or heading_hits or body_hits or url_hits:
                matched.append(term)

            # Simple transparent field-weighted scoring for the first version.
            score += min(title_hits, 3) * 10
            score += min(heading_hits, 3) * 5
            score += min(body_hits, 5) * 2
            score += min(url_hits, 2) * 1

        if not matched:
            continue

        title_normalized = " ".join(title_tokens)
        body_normalized = " ".join(body_tokens)
        if len(query_terms) > 1 and phrase in title_normalized:
            score += 8
        elif len(query_terms) > 1 and phrase in body_normalized:
            score += 3

        score += 4 * (len(set(matched)) / len(set(query_terms)))

        ranked.append({
            "document_id": document.get("document_id", ""),
            "title": fields["title"] or fields["url"] or "Untitled page",
            "url": fields["url"],
            "snippet": _make_snippet(fields, set(matched)),
            "score": round(score, 2),
            "matched_terms": matched,
        })

    ranked.sort(key=lambda item: (-item["score"], item["title"].casefold()))
    return ranked[:limit]
