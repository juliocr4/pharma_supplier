import sys

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import Sitemap
from pharma_supplier.logger_config import get_logger
from pharma_supplier.db.repositories import SitemapItemRepository
from pharma_supplier.schemas.sitemap_item import SitemapItemCreate
from pharma_supplier.scrapping.utils.crawl import build_session, crawl_sitemap
from pharma_supplier.config import sitemap_settings, sitemap_crawler_settings


log = get_logger("crawl_sitemaps")
OUTPUT_DIR = sitemap_settings.OUTPUT_DIR
TIMEOUT = sitemap_crawler_settings.TIMEOUT
MAX_DEPTH = sitemap_crawler_settings.MAX_DEPTH
USER_AGENT : sitemap_crawler_settings.USER_AGENT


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
                for entry in crawl_sitemap(session, log, website_folder, sitemap_url, visited, guessed=not in_robots):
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