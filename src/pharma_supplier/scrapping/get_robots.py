from concurrent.futures import ThreadPoolExecutor, as_completed
from sqlalchemy import select
from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

from pharma_supplier.logger_config import get_logger
from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import Website
from pharma_supplier.db.repositories import RobotRepository
from pharma_supplier.scrapping.utils import fetch_robots, save_robots, build_session
from pharma_supplier.config import robot_settings


log = get_logger("get_robots")


def main() -> None:
    robot_settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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

        with logging_redirect_tqdm(), ThreadPoolExecutor(robot_settings.MAX_WORKERS) as pool:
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
