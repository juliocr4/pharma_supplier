from concurrent.futures import ThreadPoolExecutor, as_completed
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
from pharma_supplier.schemas import RobotCreate
from pharma_supplier.db.repositories import RobotRepository
from dataclasses import dataclass
from typing import Tuple

OUTPUT_DIR = Path(__file__).resolve().parents[3] / "robots"
TIMEOUT = (5, 15)
MAX_WORKERS = 10
USER_AGENT = "Mozilla/5.0 (compatible; RobotsCollector/1.0)"

log = get_logger("get_robots")


@dataclass
class FetchResult:
    robot: RobotCreate
    content: str = ""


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
    bases = candidate_bases(root_url)
    robot = RobotCreate(website_id=website_id, url=bases[0], found_robots=False)

    errors = []

    for base in bases:
        url = f"{base}/robots.txt"
        try:
            response = session.get(url, timeout=TIMEOUT)
            robot.status_code = response.status_code
        except requests.RequestException as exc:
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
            continue

        robot.url = robot.url or base

        if response.status_code == 200 and looks_like_robots(response):
            robot.url = base
            robot.found_robots = True
            return FetchResult(robot = robot, content = response.text)

        errors.append(f"{url}: HTTP {response.status_code}")

    robot.error = " | ".join(errors)
    return FetchResult(robot = robot)


def save_robots(root_url: str, content: str) -> Tuple[Path,str]:
    filename = f"{urlsplit(root_url).hostname}.txt"
    path = OUTPUT_DIR / filename
    path.write_text(content, encoding="utf-8")
    return path, filename


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with DatabaseConnection() as db:
        db.connect()
        sites = [
            (s.website_id, str(s.root_url))
            for s in db.session().scalars(select(Website)).all()
        ]
        repository = RobotRepository(session=db.session())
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

                if result.robot.found_robots:
                    path, filename = save_robots(result.robot.url, result.content)
                    result.robot.filename = filename
                    log.debug("Saved %s", path)
                    found += 1
                else:
                    log.warning("No robots.txt for %s -> %s", result.robot.url, result.robot.error)
                    missing += 1

                repository.create(data = result.robot)

        log.info("Done. robots.txt found: %d, not found/failed: %d", found, missing)


if __name__ == "__main__":
    main()
