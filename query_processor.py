import re
import unicodedata


MAX_QUERY_LENGTH = 200


STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "am", "be", "been", "being", "and", "or", "but",
    "for", "to", "of", "in", "on", "at", "by", "with",
    "from", "as", "it", "this", "that", "these", "those",
    "i", "me", "my", "you", "your", "we", "our",
    "he", "she", "they", "them", "his", "her",
    "how", "what", "when", "where", "why", "who",
    "which", "can", "could", "do", "does", "did"
}


def validate_query(query):

    if not isinstance(query, str):
        return False, "Query must be text."

    if not query.strip():
        return False, "Query cannot be empty."

    if len(query) > MAX_QUERY_LENGTH:
        return False, "Query is too long."

    return True, "Valid query."


def clean_query(query):
    """Normalize text while preserving Unicode letters and combining marks.

    Python's regular-expression ``\\w`` class does not retain every combining
    mark used by scripts such as Devanagari, so clean characters by Unicode
    category instead of stripping those marks from Hindi words.
    """
    query = unicodedata.normalize("NFKC", query)
    cleaned = []

    for character in query:
        category = unicodedata.category(character)
        if character.isspace() or category[0] in {"L", "M", "N"}:
            cleaned.append(character)
        else:
            cleaned.append(" ")

    return "".join(cleaned)


def normalize_query(query):

    query = query.casefold()

    query = " ".join(query.split())

    return query


def tokenize_query(query):

    return query.split()


def remove_stopwords(tokens):

    return [
        word for word in tokens
        if word not in STOPWORDS
    ]


def process_query(query):

    valid, message = validate_query(query)

    if not valid:
        return {
            "valid": False,
            "message": message,
            "original_query": query if isinstance(query, str) else "",
            "cleaned_query": "",
            "normalized_query": "",
            "tokens": [],
            "filtered_tokens": [],
            "processed_query": ""
        }

    cleaned = clean_query(query)

    normalized = normalize_query(cleaned)

    tokens = tokenize_query(normalized)

    filtered_tokens = remove_stopwords(tokens)

    if not filtered_tokens:
        return {
            "valid": False,
            "message": "No searchable words found.",
            "original_query": query,
            "cleaned_query": cleaned,
            "normalized_query": normalized,
            "tokens": tokens,
            "filtered_tokens": [],
            "processed_query": ""
        }

    return {
        "valid": True,
        "message": "Query processed successfully.",
        "original_query": query,
        "cleaned_query": cleaned,
        "normalized_query": normalized,
        "tokens": tokens,
        "filtered_tokens": filtered_tokens,
        "processed_query": " ".join(filtered_tokens)
    }