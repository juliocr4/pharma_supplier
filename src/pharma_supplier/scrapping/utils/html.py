from lxml import etree
import re
from pathlib import Path
from urllib.parse import urlsplit
import hashlib

import logging
from pharma_supplier.scrapping.utils.ld_json import extract_jsonld_product
from pharma_supplier.scrapping.utils.invima_codes import extract_invima_codes


_HTML_PARSER = etree.HTMLParser(encoding="utf-8")

def html_to_text(
        html: str,
        log: logging.Logger) -> str:
    """Visible text of the page, one text node per line (scripts, styles, comments removed)."""
    try:
        # Parse bytes with an explicit encoding: avoids lxml's error on str input that
        # contains an XML encoding declaration.
        root = etree.fromstring(html.encode("utf-8"), _HTML_PARSER)
        if root is None:
            return ""
        etree.strip_elements(
            root, "script", "style", "noscript", "template", "svg", etree.Comment, with_tail=False
        )
        lines = (" ".join(chunk.split()) for chunk in root.itertext())
        return "\n".join(line for line in lines if line)
    except (etree.LxmlError, ValueError):
        log.debug("Could not parse HTML body", exc_info=True)
        return ""

def save_body_text(url: str, text: str, directory: Path) -> str:
    """Write the page text to <directory>/<host>_<hash>.txt and return the path.
    The name is derived from the URL, so concurrent threads never write the same file."""
    host = re.sub(r"[^\w.-]", "_", urlsplit(url).hostname or "unknown")
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]
    directory.mkdir(parents=True, exist_ok=True)

    path = directory / f"{host}_{digest}.txt"
    path.write_text(f"URL: {url}\n\n{text}\n", encoding="utf-8")
    return str(path)


def process_page(page_url: str, html: str, no_invima_dir: Path, log: logging.Logger) -> tuple[dict | None, list[str], str | None]:
    """CPU/disk-bound work for one page: JSON-LD fields, INVIMA codes, and the body-text dump.
    Runs in a worker thread so it doesn't block the event loop."""
    data = extract_jsonld_product(html, page_url)
    text = html_to_text(html, log)

    ld_codes = extract_invima_codes(data["code_text"]) if data and data["code_text"] else []
    codes = list(dict.fromkeys(ld_codes + extract_invima_codes(text)))

    body_file = None
    if not codes and text:
        body_file = save_body_text(page_url, text, no_invima_dir)
    return data, codes, body_file
