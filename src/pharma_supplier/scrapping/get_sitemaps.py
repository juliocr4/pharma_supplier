import re
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlsplit, urlunsplit

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import Robot
from pharma_supplier.db.repositories import SitemapRepository
from pharma_supplier.schemas.sitemap import SitemapCreate

from pharma_supplier.logger_config import get_logger

ROBOTS_DIR = Path(__file__).resolve().parents[3] / "robots"

DEFAULT_SITEMAP_PATHS = ("/sitemap.xml", "/sitemap_index.xml")

TRY_DEFAULTS_WITHOUT_ROBOTS = True

SITEMAP_DIRECTIVE = re.compile(r"^\s*sitemap\s*:\s*(\S+)", re.IGNORECASE | re.MULTILINE)

log = get_logger("get_sitemaps")


class RobotInfo(NamedTuple):
    """Plain snapshot of a Robot row, so ORM expiry after a rollback can't bite us."""
    website_id: int
    url: str
    filename: str
    found_robots: bool


def extract_sitemap_urls(robots_text: str) -> list[str]:
    """Return unique, valid http(s) sitemap URLs declared in a robots.txt."""
    urls = []
    for match in SITEMAP_DIRECTIVE.finditer(robots_text):
        url = match.group(1)
        parts = urlsplit(url)
        if parts.scheme in ("http", "https") and parts.netloc:
            urls.append(url)
    return list(dict.fromkeys(urls))  # dedupe, keep order


def default_sitemap_urls(site_url: str) -> list[str]:
    """Common sitemap locations, always built from scheme://host (no stray paths or slashes)."""
    parts = urlsplit(site_url)
    base = urlunsplit((parts.scheme, parts.netloc, "", "", ""))
    return [base + path for path in DEFAULT_SITEMAP_PATHS]


def read_robots(filename: str) -> str | None:
    try:
        return (ROBOTS_DIR / filename).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        log.warning("robots file missing on disk: %s", filename)
        return None


def candidate_sitemaps(robot: RobotInfo) -> list[tuple[str, bool]]:
    """(url, found_in_robots) pairs for a site."""
    text = read_robots(robot.filename) if robot.found_robots else None
    declared = extract_sitemap_urls(text) if text else []
    if declared:
        return [(url, True) for url in declared]
    return [(url, False) for url in default_sitemap_urls(robot.url)]


def main() -> None:
    created = duplicates = errors = 0

    with DatabaseConnection() as db:
        db.connect()
        session = db.session()
        robots = [
            RobotInfo(r.website_id, str(r.url), r.filename, r.found_robots)
            for r in session.scalars(select(Robot)).all()
        ]
        repository = SitemapRepository(session=session)
        log.info("Processing %d robots entries", len(robots))

        for robot in robots:
            if not robot.found_robots and not TRY_DEFAULTS_WITHOUT_ROBOTS:
                continue

            for url, in_robots in candidate_sitemaps(robot):
                sitemap = SitemapCreate(
                    website_id=robot.website_id,
                    url=url,
                    founded_in_robots=in_robots,
                )
                try:
                    repository.create(data=sitemap)
                    created += 1
                    log.debug("Stored %s (in_robots=%s)", url, in_robots)
                except IntegrityError:
                    session.rollback()
                    duplicates += 1
                    log.debug("Already stored: %s", url)
                except Exception:
                    session.rollback()
                    errors += 1
                    log.exception("Could not store %s", url)

    log.info("Done. created=%d duplicates=%d errors=%d", created, duplicates, errors)


if __name__ == "__main__":
    main()
