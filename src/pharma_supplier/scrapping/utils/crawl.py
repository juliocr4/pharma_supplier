import xml.etree.ElementTree as ET
from collections.abc import Iterator
from dataclasses import dataclass
from urllib.parse import urlsplit
import gzip
import logging
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from pharma_supplier.config import sitemap_settings, sitemap_crawler_settings


OUTPUT_DIR = sitemap_settings.OUTPUT_DIR
TIMEOUT = sitemap_crawler_settings.TIMEOUT
MAX_DEPTH = sitemap_crawler_settings.MAX_DEPTH
USER_AGENT : sitemap_crawler_settings.USER_AGENT


@dataclass(frozen=True)
class PageEntry:
    """
    Class for storing items found in sitemap.

    Attributes
    ----------
    url : str
        Item's URL.
    lastmod : str | None
        Last time this item was modified or None in case this data is missing.
    sitemap_url : str
        The sitemap's URL where this item was found.
    """

    url: str
    lastmod: str | None
    sitemap_url: str


def build_session() -> requests.Session:
    """
        Builds a requests's Session

        Returns
        -------
        requests.Session
            A requests's Session.
        """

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
    """
    Cut a string by the last '}' and take the right part e.g.:
    '{http://www.sitemaps.org/schemas/sitemap/0.9}url' -> 'url' (namespace-agnostic).

    Parameters
    ----------
    tag : str
        The tag's string to be processed.

    Returns
    -------
    str
        The string containing only the tag's name without the namespace.
    """

    return tag.rsplit("}", 1)[-1]


def child_text(element: ET.Element, name: str) -> str | None:
    """
    Search in the element's children one with the tag equal to 'name' that isn't empty.

    Parameters
    ----------
    element : ET.element
        The tree's element where the child is searched.
    name : str
        The child's name to be searched.

    Returns
    -------
    str | None
        The stripped child's text if found None otherwise.
    """

    for child in element:
        if local_name(child.tag) == name and child.text and child.text.strip():
            return child.text.strip()
    return None


def is_http_url(value: str) -> bool:
    """
    Returns if a string looks like a valid http or https URL.

    Parameters
    ----------
    value : str
        The URL's string to be evaluated.

    Returns
    -------
    bool
        If the URL looks like a valid one.
    """

    parts = urlsplit(value)
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def fetch_xml(session: requests.Session, url: str) -> ET.Element:
    """
    Fetch the content of the sitemap's URL and return an ET element.

    Parameters
    ----------
    session : requests.Session
        A request session.
    url : str
        The URL to be requested.

    Returns
    -------
    ET.Element
        The ET tree of the URL.
    """

    response = session.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    content = response.content
    if content[:2] == b"\x1f\x8b":
        content = gzip.decompress(content)
    return ET.fromstring(content)


def crawl_sitemap(
    session: requests.Session,
    log: logging.Logger,
    website_folder: Path,
    url: str,
    visited: set[str],
    depth: int = 0,
    guessed: bool = False,
) -> Iterator[PageEntry]:
    """Yield every page URL under `url`, following <sitemapindex> files recursively.

    `guessed=True` marks default-path sitemaps (e.g. /sitemap.xml) that were never
    seen in robots.txt, where a 404 is expected and not worth a warning.

    Parameters
    ----------
    session : requests.Session
        A request session.
    website_folder : pathlib.Path
        Path to the folder with sitemap's content.
    url : str
        Sitemap's URL.
    visited : bool
        If this site was visited already.
    depth : int
        Current tree's depth level. Default is 0.
    guessed : bool
        If the sitemap was guessed or not.

    Returns
    -------
    Iterator[PageEntry]
        An iterator of the PageEntry class.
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