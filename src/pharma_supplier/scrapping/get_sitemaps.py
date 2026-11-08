import re
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import Robot
from pharma_supplier.db.repositories import SitemapRepository
from pharma_supplier.schemas.sitemap import SitemapCreate
from pharma_supplier.logger_config import get_logger
from pharma_supplier.scrapping.utils import RobotInfo, candidate_sitemaps
from pharma_supplier.config import sitemap_settings, robot_settings


ROBOTS_DIR = robot_settings.OUTPUT_DIR
DEFAULT_SITEMAP_PATHS = sitemap_settings.DEFAULT_SITEMAP_PATHS
TRY_DEFAULTS_WITHOUT_ROBOTS = sitemap_settings.TRY_DEFAULTS_WITHOUT_ROBOTS
SITEMAP_DIRECTIVE = re.compile(r"^\s*sitemap\s*:\s*(\S+)", re.IGNORECASE | re.MULTILINE)

log = get_logger("get_sitemaps")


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
