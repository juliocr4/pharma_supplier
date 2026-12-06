import sys
import pandas as pd
from pathlib import Path
import os

from configuration import get_logger
from web_scraping.scraping.utils import save_stores


log = get_logger("etl_websites")

def main() -> int:
    log.info("Starting etl_websites")

    filepath = Path(os.getenv("DATALAKE_DIR", "/datalake/web_scraping/raw"))/"websites.csv"

    df = pd.read_csv(filepath)
    df = df[['root_url', 'store_name', 'commercial_id', 'scraped_at']]
    stores = df.to_dict(orient='records')

    try:
        created, duplicates, failed = save_stores(stores, log = log)
    except Exception:
        log.exception("Database error, nothing more could be saved")
        return 1

    log.info("Done. created=%d duplicates=%d failed=%d", created, duplicates, failed)
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        log.warning("Interrupted by user")
        sys.exit(130)