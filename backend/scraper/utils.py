from urllib.parse import urljoin, urlparse


def make_absolute_url(base_url: str, href: str) -> str:
    if not href:
        return ""
    href = href.strip()
    # Already absolute
    parsed = urlparse(href)
    if parsed.scheme in ("http", "https"):
        return href
    return urljoin(base_url, href)


def is_http_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https")
