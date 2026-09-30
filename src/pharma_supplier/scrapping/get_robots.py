from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from sqlalchemy import select
from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

from pharma_supplier.logger_config import get_logger
from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import Website
from pharma_supplier.db.repository import WebsiteRepository
from pharma_supplier.schemas.website import WebsiteUpdate

OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent.parent / "robots"
TIMEOUT = (5, 15)
MAX_WORKERS = 10
USER_AGENT = "Mozilla/5.0 (compatible; RobotsCollector/1.0)"

log = get_logger("get_robots")


@dataclass
class FetchResult:
    website_id: int
    root_url: str
    verified_url: str | None = None
    content: str | None = None
    error: str | None = None


def candidate_bases(root_url: str) -> list[str]:
    parts = urlsplit(root_url)
    netloc = parts.netloc
    alt = netloc.removeprefix("www.") if netloc.startswith("www.") else f"www.{netloc}"
    return [
        urlunsplit((parts.scheme, netloc, "", "", "")),
        urlunsplit((parts.scheme, alt, "", "", "")),
    ]


def looks_like_robots(response: requests.Response) -> bool:
    content_type = response.headers.get("Content-Type", "").lower()
    head = response.text[:500].lower()
    return "html" not in content_type and "<html" not in head and "<!doctype" not in head


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=2,
        backoff_factor=0.5,
        status_forcelist=(403, 429, 500, 502, 503, 504),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_maxsize=MAX_WORKERS)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers["User-Agent"] = USER_AGENT
    return session


def fetch_robots(session: requests.Session, website_id: int, root_url: str) -> FetchResult:
    result = FetchResult(website_id=website_id, root_url=root_url)
    errors = []

    for base in candidate_bases(root_url):
        url = f"{base}/robots.txt"
        try:
            response = session.get(url, timeout=TIMEOUT)
        except requests.RequestException as exc:
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
            continue

        result.verified_url = result.verified_url or base

        if response.status_code == 200 and looks_like_robots(response):
            result.verified_url = base
            result.content = response.text
            return result

        errors.append(f"{url}: HTTP {response.status_code}")

    result.error = " | ".join(errors)
    return result


def save_robots(root_url: str, content: str) -> Path:
    path = OUTPUT_DIR / f"{urlsplit(root_url).hostname}.txt"
    path.write_text(content, encoding="utf-8")
    return path


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with DatabaseConnection() as db:
        db.connect()
        sites = [
            (s.website_id, str(s.root_url))
            for s in db.session().scalars(select(Website)).all()
        ]
        repository = WebsiteRepository(session=db.session())
        log.info("Found %d sites", len(sites))

        found = missing = 0
        session = build_session()

        with logging_redirect_tqdm(), ThreadPoolExecutor(MAX_WORKERS) as pool:
            futures = [pool.submit(fetch_robots, session, wid, url) for wid, url in sites]

            for future in tqdm(as_completed(futures), total=len(futures)):
                try:
                    result = future.result()
                except Exception:
                    log.exception("Unexpected error in worker")
                    missing += 1
                    continue

                if result.verified_url:
                    try:
                        repository.update(
                            website_id=result.website_id,
                            data=WebsiteUpdate(verified_url=result.verified_url),
                        )
                    except Exception:
                        log.exception("DB update failed for %s", result.root_url)

                if result.content is not None:
                    path = save_robots(result.root_url, result.content)
                    log.debug("Saved %s", path)
                    found += 1
                else:
                    log.warning("No robots.txt for %s -> %s", result.root_url, result.error)
                    missing += 1

        log.info("Done. robots.txt found: %d, not found/failed: %d", found, missing)


if __name__ == "__main__":
    main()
