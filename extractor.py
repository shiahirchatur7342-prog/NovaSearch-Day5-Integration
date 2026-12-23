from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup


def _usable_link(href):
    if not href:
        return False
    parsed = urlparse(href.strip())
    if parsed.scheme and parsed.scheme not in ("http", "https"):
        return False
    return True


def extract_content(html, base_url=None):
    """Extract a page title, headings, paragraphs and HTTP(S) links.

    When base_url is supplied, relative links are resolved to absolute URLs.
    """
    if not isinstance(html, str) or not html.strip():
        raise ValueError("html must be a non-empty string")

    soup = BeautifulSoup(html, "html.parser")

    for unwanted in soup(["script", "style", "noscript", "template"]):
        unwanted.decompose()

    title_tag = soup.find("title")
    title = title_tag.get_text(" ", strip=True) if title_tag else ""

    headings = [
        tag.get_text(" ", strip=True)
        for tag in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
    ]
    paragraphs = [tag.get_text(" ", strip=True) for tag in soup.find_all("p")]

    links = []
    seen = set()
    for tag in soup.find_all("a", href=True):
        href = tag.get("href", "").strip()
        if not _usable_link(href):
            continue
        link = urljoin(base_url, href) if base_url else href
        if link not in seen:
            seen.add(link)
            links.append(link)

    headings = [item for item in headings if item]
    paragraphs = [item for item in paragraphs if item]

    return {
        "title": title,
        "headings": headings,
        "paragraphs": paragraphs,
        "links": links,
    }
