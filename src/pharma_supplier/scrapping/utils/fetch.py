from collections import defaultdict
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from typing import Tuple
import httpx
from tqdm import tqdm
import random
import asyncio
from decimal import Decimal
from dataclasses import dataclass, field
import logging

from pharma_supplier.scrapping.utils.invima_codes import classify
from pharma_supplier.schemas.sitemap_item import SitemapItemCreate
from pharma_supplier.scrapping.utils import process_page
from pharma_supplier.config import scrape_settings

PER_DOMAIN_CONCURRENCY = scrape_settings.PER_DOMAIN_CONCURRENCY
MAX_CONNECTIONS = scrape_settings.MAX_CONNECTIONS
MAX_RETRIES = scrape_settings.MAX_RETRIES
BACKOFF_BASE = scrape_settings.BACKOFF_BASE
RETRY_STATUS = scrape_settings.RETRY_STATUS
NO_INVIMA_DIR = scrape_settings.NO_INVIMA_DIR
ROW_FIELDS = scrape_settings.ROW_FIELDS

#TODO: Put this in a yaml config file
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "es-CO,es;q=0.9,en;q=0.5",
}

@dataclass
class PriceResult:
    """One scraped product page. Field names match the `products` table columns.
    Fields can be None in case the data isn't found.

    Attributes
    ----------
    item_id : int
        The item's id.
    scraped_at : str
      The date and time at which the item was scraped in string format. Default is ''
    url : str | None
        The product's URL.
    sku : str | None
        The stock keeping unit of the product.
    name : str | None
        Product's name.
    brand : str | None
        The product's brand.
    supplier_name : str | None
            The supplier's name. i.e. The online store's name.
    price : decimal.Decimal | None
        Product's price.
    currency : str | None
        The currency in which the price is displayed.
    availability : str | None
        Availability according to https://schema.org
        e.g. https://schema.org/InStock or https://schema.org/Discontinued.
    in_stock : bool | None
        If the product has stock or not.
    invima_code : str | None
        The product's sanitary register provided by the INVIMA.
    invima_segment : str | None
        The group that the product belongs to e.g. Medicaments (M), Medical Devices (DM).
    body_file : str | None
        File path to the file storing the HTML code when no INVIMA code was found to further debugging.
    error : str | None
        Error message in case that the scraping process fails.
    """

    item_id: int                       # the URL we requested
    scraped_at: str = ""
    url: str | None = None                # product URL: JSON-LD url / @id / ..., else the final page URL
    sku: str | None = None
    name: str | None = None
    brand: str | None = None
    supplier_name: str | None = None
    price: Decimal | None = None
    currency: str | None = None
    availability: str | None = None       # normalized schema.org value, e.g. "InStock"
    in_stock: bool | None = None          # None = page didn't say
    invima_codes: list[str] = field(default_factory=list)  # all codes found, in page order
    invima_code: str | None = None        # first code
    invima_segment: str | None = None     # segment of the first code
    body_file: str | None = None          # set only when NO code was found
    error: str | None = None

    @property
    def ok(self) -> bool:
        """"
        Check if the product is ok or has an error.

        Returns
        -------
        bool
            True if product is free of errors and False otherwise
        """

        return self.error is None


def retry_after_seconds(resp: httpx.Response) -> float | None:
    value = resp.headers.get("Retry-After", "")
    return min(float(value), 60.0) if value.isdigit() else None


async def fetch_html(
        client: httpx.AsyncClient,
        log: logging.Logger,
        url: str,
        sem: asyncio.Semaphore) -> tuple[str, str]:
    """GET with retries on transport errors / 429 / 5xx. Returns (html, final_url after redirects).
    Sleeps outside the semaphore."""
    for attempt in range(MAX_RETRIES + 1):
        delay = BACKOFF_BASE * 2**attempt + random.uniform(0, BACKOFF_BASE)
        try:
            async with sem:
                resp = await client.get(url)
        except httpx.TransportError as exc:  # timeouts, connection resets, DNS...
            if attempt == MAX_RETRIES:
                raise
            log.debug("Retry %d for %s after %s", attempt + 1, url, type(exc).__name__)
        else:
            if resp.status_code not in RETRY_STATUS or attempt == MAX_RETRIES:
                resp.raise_for_status()
                return resp.text, str(resp.url)
            delay = retry_after_seconds(resp) or delay
            log.debug("Retry %d for %s after HTTP %d", attempt + 1, url, resp.status_code)
        await asyncio.sleep(delay)
    raise RuntimeError("unreachable")


async def fetch_price(
    client: httpx.AsyncClient,
    log: logging.Logger,
    sitemap_item: SitemapItemCreate,
    semaphores: dict[str, asyncio.Semaphore],
    no_invima_dir: Path = NO_INVIMA_DIR,
) -> PriceResult:
    """Never raises: failures come back as PriceResult(error=...) so one URL can't sink the batch.
    INVIMA fields are filled even when the page has no JSON-LD price."""
    result = PriceResult(item_id=sitemap_item.item_id, url=sitemap_item.url, scraped_at=datetime.now(timezone.utc).isoformat())
    try:
        text, final_url = await fetch_html(client, log, sitemap_item.url, semaphores[urlsplit(sitemap_item.url).hostname or ""])
        result.url = final_url
        data, codes, body_file = await asyncio.to_thread(process_page, final_url, text, no_invima_dir, log)

        result.invima_codes = codes
        result.invima_code = codes[0] if codes else None
        result.invima_segment = classify(codes[0]) if codes else None
        result.body_file = body_file

        if data is None:
            result.error = "no Product price in JSON-LD"
        else:
            data.pop("code_text")
            data["url"] = data["url"] or final_url
            for key, value in data.items():
                setattr(result, key, value)
    except httpx.HTTPStatusError as exc:
        result.error = f"HTTP {exc.response.status_code}"
    except httpx.HTTPError as exc:
        result.error = f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        log.exception("Unexpected error scraping %s", sitemap_item.url)
        result.error = f"{type(exc).__name__}: {exc}"
    return result


async def scrape_batch(
    items: Tuple[SitemapItemCreate],
    log: logging.Logger,
    on_result: Callable[[PriceResult], None] | None = None,
    show_progress: bool = True,
    no_invima_dir: Path = NO_INVIMA_DIR,
) -> list[PriceResult]:
    """Scrape all URLs concurrently. `on_result` is called as each one finishes, so you can
    write to the DB incrementally instead of losing everything if the run dies halfway."""
    semaphores: dict[str, asyncio.Semaphore] = defaultdict(
        lambda: asyncio.Semaphore(PER_DOMAIN_CONCURRENCY)
    )
    limits = httpx.Limits(max_connections=MAX_CONNECTIONS, max_keepalive_connections=MAX_CONNECTIONS // 2)
    # pool=None: waiting for a free connection is bounded by the semaphores, and must not
    # count against the 15s request timeout (50 stores x 8 > MAX_CONNECTIONS would raise PoolTimeout)
    timeout = httpx.Timeout(15.0, connect=5.0, pool=None)
    #unique_urls = list(dict.fromkeys(urls))

    results: list[PriceResult] = []
    async with httpx.AsyncClient(
        headers=HEADERS, timeout=timeout, limits=limits, follow_redirects=True
    ) as client:
        tasks = [asyncio.create_task(fetch_price(client, log, i, semaphores, no_invima_dir)) for i in items]
        try:
            with tqdm(total=len(tasks), disable=not show_progress) as bar:
                for finished in asyncio.as_completed(tasks):
                    result = await finished
                    results.append(result)
                    if on_result:
                        on_result(result)
                    bar.update()
        finally:
            for task in tasks:  # on Ctrl+C / error, don't leave requests running
                task.cancel()

    ok = sum(r.ok for r in results)
    log.info("Scraped %d URLs: %d ok, %d failed", len(results), ok, len(results) - ok)
    return results