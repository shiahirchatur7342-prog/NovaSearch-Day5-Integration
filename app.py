from flask import Flask, render_template, request
from urllib.parse import urlparse
import ipaddress
import socket

from crawler import fetch_page
from extractor import extract_content
from document_store import DocumentStore
from query_processor import process_query
from search_engine import search_documents

app = Flask(__name__)

store = DocumentStore()

# Supported website shortcuts
WEBSITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "facebook": "https://www.facebook.com",
    "github": "https://github.com",
    "wikipedia": "https://www.wikipedia.org"
}


def is_safe_url(url):
    """Check whether a URL uses a public HTTP or HTTPS address."""
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname or parsed.username or parsed.password:
            return False

        _ = parsed.port

        addresses = socket.getaddrinfo(
            parsed.hostname,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (ValueError, OSError):
        return False


# Homepage and Search
@app.route("/", methods=["GET", "POST"])
def home():

    search = ""
    message = ""
    result = None
    results = []

    if request.method == "POST":

        search = request.form.get("search", "").strip()

        if not search:
            message = "Please enter something to search."

        else:
            website_name = search.lower()

            # 1. Search supported website shortcuts
            result = WEBSITES.get(website_name)

            # 2. Search indexed documents
            processed = process_query(search)

            if processed["valid"]:

                results = search_documents(
                    processed,
                    store.get_all_documents()
                )

            # 3. Display appropriate message
            if result and results:
                message = (
                    f"Website found and {len(results)} "
                    "matching indexed page(s) found."
                )

            elif result:
                message = f"Website found: {search}"

            elif results:
                message = (
                    f"Found {len(results)} matching indexed page(s)."
                )

            else:
                message = (
                    "No matching website or indexed documents found."
                )

    return render_template(
        "index.html",
        search=search,
        message=message,
        result=result,
        results=results
    )


# Crawler
@app.route("/crawl", methods=["GET", "POST"])
@app.route("/nova-crawler", methods=["GET", "POST"])
def crawl():

    message = ""
    message_type = "info"
    submitted_url = ""

    if request.method == "POST":

        submitted_url = request.form.get("url", "").strip()

        if not is_safe_url(submitted_url):

            message = (
                "Invalid or unsafe website URL. "
                "Use a public HTTP or HTTPS address."
            )

            message_type = "error"

        else:

            html = fetch_page(submitted_url)

            if html is None:

                message = (
                    "Crawling failed. The website may have "
                    "denied the request or did not respond."
                )

                message_type = "error"

            else:

                try:

                    extracted = extract_content(
                        html,
                        base_url=submitted_url
                    )

                    document = store.add_document(
                        submitted_url,
                        extracted
                    )

                    message = (
                        "Website crawled and indexed successfully. "
                        f"Document ID: {document['document_id']}"
                    )

                    message_type = "success"

                except (ValueError, OSError):

                    app.logger.exception(
                        "Could not process or store crawled page"
                    )

                    message = (
                        "The webpage was fetched, but processing "
                        "or storage failed."
                    )

                    message_type = "error"

    all_documents = store.get_all_documents()

    domain_names = {
        (urlparse(doc.get("url", "")).hostname or "").lower()
        for doc in all_documents
        if doc.get("url")
    }

    domain_names.discard("")

    return render_template(
        "crawl.html",
        message=message,
        message_type=message_type,
        submitted_url=submitted_url,
        document_count=len(all_documents),
        domain_count=len(domain_names),
        recent_documents=list(reversed(all_documents[-5:]))
    )


# Documents
@app.route("/documents")
def documents():

    all_documents = store.get_all_documents()

    return render_template(
        "documents.html",
        documents=all_documents,
        message=""
    )


# Delete Document
@app.route("/delete/<document_id>", methods=["POST"])
def delete_document(document_id):

    deleted = store.delete_document(document_id)

    message = (
        "Document deleted successfully!"
        if deleted
        else "Document not found!"
    )

    return render_template(
        "documents.html",
        documents=store.get_all_documents(),
        message=message
    )


if __name__ == "__main__":

    app.run(debug=True)