import gzip
import logging
import sys
#import defusedxml.ElementTree as ET
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from dataclasses import dataclass
from urllib.parse import urlsplit

import requests
from requests.adapters import HTTPAdapter
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm
from urllib3.util.retry import Retry

from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import Sitemap
from pharma_supplier.logger_config import get_logger

from pharma_supplier.db.repositories import SitemapItemRepository
from pharma_supplier.schemas.sitemap_item import SitemapItemCreate

from pathlib import Path

log = get_logger("crawl_sitemaps")

TIMEOUT = (5, 30)
MAX_DEPTH = 5
USER_AGENT = "Mozilla/5.0 (compatible; SitemapCollector/1.0)"

OUTPUT_DIR = Path(__file__).resolve().parents[3] / "sitemaps"


@dataclass(frozen=True)
class PageEntry:
    url: str
    lastmod: str | None
    sitemap_url: str


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=2,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers["User-Agent"] = USER_AGENT
    return session


def local_name(tag: str) -> str:
    """'{http://www.sitemaps.org/schemas/sitemap/0.9}url' -> 'url' (namespace-agnostic)."""
    return tag.rsplit("}", 1)[-1]


def child_text(element: ET.Element, name: str) -> str | None:
    for child in element:
        if local_name(child.tag) == name and child.text and child.text.strip():
            return child.text.strip()
    return None


def is_http_url(value: str) -> bool:
    parts = urlsplit(value)
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def fetch_xml(session: requests.Session, url: str) -> ET.Element:
    response = session.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    content = response.content
    if content[:2] == b"\x1f\x8b":
        content = gzip.decompress(content)
    return ET.fromstring(content)


def crawl_sitemap(
    session: requests.Session,
    website_folder: Path,
    url: str,
    visited: set[str],
    depth: int = 0,
    guessed: bool = False,
) -> Iterator[PageEntry]:
    """Yield every page URL under `url`, following <sitemapindex> files recursively.

    `guessed=True` marks default-path sitemaps (e.g. /sitemap.xml) that were never
    seen in robots.txt, where a 404 is expected and not worth a warning.
    """
    if url in visited:
        log.debug("Already visited, skipping: %s", url)
        return
    visited.add(url)

    if depth > MAX_DEPTH:
        log.warning("Max depth (%d) exceeded, skipping: %s", MAX_DEPTH, url)
        return

    miss_level = logging.DEBUG if guessed else logging.WARNING
    try:
        root = fetch_xml(session, url)
    except requests.RequestException as exc:
        log.log(miss_level, "Fetch failed %s: %s: %s", url, type(exc).__name__, exc)
        return
    except (ET.ParseError, OSError, EOFError) as exc:
        log.log(miss_level, "Not a valid sitemap %s: %s: %s", url, type(exc).__name__, exc)
        return

    kind = local_name(root.tag)

    try:
        tree = ET.ElementTree(root)
        parts = urlsplit(url)
        tree.write(website_folder/parts.path.replace('/',''), encoding="utf-8", xml_declaration=True)
    except Exception as e:
        log.warning(f"Can't save file %s: ", str(url))

    if kind == "sitemapindex":
        children = []
        for element in root:
            if local_name(element.tag) == "sitemap":
                loc = child_text(element, "loc")
                if loc and is_http_url(loc):
                    children.append(loc)
        log.info("%sIndex %s -> %d child sitemaps", "  " * depth, url, len(children))
        for child_url in children:
            yield from crawl_sitemap(session, website_folder, child_url, visited, depth + 1)

    elif kind == "urlset":
        count = 0
        for element in root:
            if local_name(element.tag) != "url":
                continue
            loc = child_text(element, "loc")
            if loc and is_http_url(loc):
                count += 1
                yield PageEntry(url=loc, lastmod=child_text(element, "lastmod"), sitemap_url=url)
        log.info("%sUrlset %s -> %d URLs", "  " * depth, url, count)

    else:
        log.log(miss_level, "Unexpected root <%s> in %s", kind, url)


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


    session = build_session()
    visited: set[str] = set()
    total_new = total_dup = total_errors = 0

    with DatabaseConnection() as db:
        db.connect()
        db_session = db.session()

        sitemaps = [
            (s.sitemap_id, s.website_id, str(s.url), bool(s.founded_in_robots))
            for s in db_session.scalars(select(Sitemap)).all()
        ]

        repository = SitemapItemRepository(session=db_session)
        log.info("Crawling %d top-level sitemaps", len(sitemaps))

        with logging_redirect_tqdm():
            for sitemap_id, website_id, sitemap_url, in_robots in tqdm(sitemaps):
                website_folder = OUTPUT_DIR/str(website_id)
                website_folder.mkdir(parents=True, exist_ok=True)

                new = dup = 0
                for entry in crawl_sitemap(session, website_folder, sitemap_url, visited, guessed=not in_robots):
                    try:
                        repository.create(
                            data=SitemapItemCreate(
                                sitemap_id = sitemap_id,
                                website_id=website_id,
                                url=entry.url,
                            )
                        )
                        new += 1
                    except IntegrityError:
                        db_session.rollback()
                        dup += 1
                    except Exception:
                        db_session.rollback()
                        total_errors += 1
                        log.exception("Could not store %s", entry.url)

                total_new += new
                total_dup += dup
                log.info("%s: %d new, %d duplicates", sitemap_url, new, dup)

    log.info("Done. new=%d duplicates=%d errors=%d", total_new, total_dup, total_errors)
    return 1 if total_errors else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        log.warning("Interrupted by user")
        sys.exit(130)