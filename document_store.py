import json
import uuid

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


class DocumentStore:
    """JSON-backed document store with duplicate URL prevention."""

    def __init__(self, file_path="data/documents.json"):

        self.file_path = Path(file_path)

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.file_path.exists():
            self._save({})

    def _load(self):

        try:
            with self.file_path.open(
                "r", encoding="utf-8"
            ) as file:

                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError(
                    "Document database must contain a JSON object"
                )

            return data

        except json.JSONDecodeError as exc:

            raise ValueError(
                f"Invalid JSON: {exc}"
            ) from exc

    def _save(self, documents):

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.file_path.open(
            "w", encoding="utf-8"
        ) as file:

            json.dump(
                documents,
                file,
                ensure_ascii=False,
                indent=2
            )

    @staticmethod
    def normalize_url(url):

        parsed = urlsplit(url.strip())

        scheme = parsed.scheme.lower()

        hostname = parsed.hostname

        if not scheme or not hostname:
            return url.strip()

        hostname = hostname.lower()

        if ":" in hostname and not hostname.startswith("["):
            hostname = f"[{hostname}]"

        port = parsed.port

        if port is not None:
            if not (
                (scheme == "http" and port == 80)
                or (scheme == "https" and port == 443)
            ):
                hostname = f"{hostname}:{port}"

        path = parsed.path or "/"

        return urlunsplit((
            scheme,
            hostname,
            path,
            parsed.query,
            ""
        ))

    def add_document(self, url, extracted):

        if not isinstance(url, str) or not url.strip():
            raise ValueError("Invalid URL")

        if not isinstance(extracted, dict):
            raise ValueError("Invalid extracted content")

        headings = extracted.get("headings", []) or []

        paragraphs = extracted.get("paragraphs", []) or []

        links = extracted.get("links", []) or []

        if not all(
            isinstance(items, list)
            for items in [headings, paragraphs, links]
        ):
            raise ValueError("Content fields must be lists")

        headings = [
            str(item).strip()
            for item in headings
            if str(item).strip()
        ]

        paragraphs = [
            str(item).strip()
            for item in paragraphs
            if str(item).strip()
        ]

        links = [
            str(item).strip()
            for item in links
            if str(item).strip()
        ]

        normalized_url = self.normalize_url(url)

        documents = self._load()

        # Find existing documents with the same normalized URL.

        matching_ids = []

        for doc_id, existing in documents.items():

            existing_url = self.normalize_url(
                existing.get("url", "")
            )

            if existing_url == normalized_url:
                matching_ids.append(doc_id)

        # Reuse the existing ID, or create a new one.

        if matching_ids:

            document_id = matching_ids[0]

            # Remove older duplicate entries for this URL.

            for duplicate_id in matching_ids[1:]:

                del documents[duplicate_id]

        else:

            document_id = str(uuid.uuid4())

        document = {
            "document_id": document_id,
            "url": normalized_url,
            "title": str(
                extracted.get("title", "") or ""
            ).strip(),

            "content": {
                "headings": headings,
                "paragraphs": paragraphs,
                "links": links,
                "text": " ".join(headings + paragraphs)
            },

            "fetched_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        documents[document_id] = document

        self._save(documents)

        return document

    def get_document(self, document_id):

        return self._load().get(document_id)

    def get_all_documents(self):

        return list(self._load().values())

    def update_document(self, document_id, updates):

        documents = self._load()

        if document_id not in documents:
            return False

        allowed = {
            "url",
            "title",
            "content"
        }

        for key, value in updates.items():

            if key in allowed:
                documents[document_id][key] = value

        self._save(documents)

        return True

    def delete_document(self, document_id):

        documents = self._load()

        if document_id not in documents:
            return False

        del documents[document_id]

        self._save(documents)

        return True