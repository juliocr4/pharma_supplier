import sys
import pandas as pd
from pathlib import Path
import os

from configuration import get_logger
from web_scraping.scraping.utils import save_stores


log = get_logger("etl_products")

def main() -> int:
    log.info("Starting etl_products")

    products_path = Path(os.getenv("DATALAKE_DIR", "/datalake/web_scraping/raw"))/"products.csv"
    items_path = Path(os.getenv("DATALAKE_DIR", "/datalake/web_scraping/raw")) / "sitemap_items.csv"

    products = pd.read_csv(products_path)
    products = products.drop(['n_stock', 'error', 'body_file'], axis = 1)

    items = pd.read_csv(items_path)

    products = products.merge(items, left_on='item_id', right_on='item_id', suffixes=("", "_x"))
    products = products.drop(['sitemap_id', 'url_x'], axis = 1)

    stores = products.to_dict(orient='records')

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