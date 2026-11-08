import asyncio
import random
import itertools
import re
from dataclasses import asdict

import pandas as pd

from pharma_supplier.logger_config import get_logger
from pharma_supplier.schemas.product import ProductCreate
from pharma_supplier.db.repositories import ProductRepository
from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.models import SitemapItem, Product
from pharma_supplier.scrapping.utils import scrape_batch
from pharma_supplier.config import scrape_settings

from sqlalchemy import select, exists
from sqlalchemy.exc import IntegrityError


log = get_logger("scrape_prices")

BATCH_SIZE = scrape_settings.BATCH_SIZE

LDJSON_RE = re.compile(
    r"""<script\b[^>]*\btype\s*=\s*["']?application/ld\+json["']?[^>]*>(.*?)</script\s*>""",
    re.IGNORECASE | re.DOTALL,
)
WRAPPERS_RE = re.compile(r"<!--|-->|<!\[CDATA\[|\]\]>|/\*.*?\*/", re.DOTALL)
REGISTRO_LABEL_RE = re.compile(r"registro|invima|sanitari", re.IGNORECASE)

def main():
    fails = pd.read_csv('fails.csv')
    fails = fails.drop_duplicates()
    fails = list(fails.fail_item_id.tolist())

    with DatabaseConnection() as db:
        db.connect()
        db_session = db.session()
        # items = [[SitemapItemCreate(
        #    item_id = 16820,
        #    sitemap_id=4, website_id=3, url="https://www.cruzverde.com.co/desmaquillante-bioderma-sensibio-h2o-eye-frasco-x-125ml/COCV_540097.html")]]

        stmt = select(SitemapItem).where(
            ~exists().where(Product.item_id == SitemapItem.item_id)).where(
            SitemapItem.item_id.notin_(fails))
        items = db_session.scalars(stmt).all()

        # items = db_session.scalars(select(SitemapItem).where(SitemapItem.item_id.not_in(prods))).all()

        log.info("Found %d items", len(items))

        random.shuffle(items)
        random.shuffle(items)
        random.shuffle(items)
        random.shuffle(items)
        random.shuffle(items)
        items = itertools.batched(items, BATCH_SIZE)

        repository = ProductRepository(session=db_session)
        success = dup = errors = 0

        for items_batch in items:
            for res in asyncio.run(scrape_batch(items_batch, log)):
                try:
                    product = ProductCreate(**asdict(res))
                except Exception as ex:
                    fails.append(res.item_id)
                    log.error("Could not create product object for %s", res.item_id)
                    errors += 1
                    continue
                try:
                    repository.create(product)
                    success += 1
                except IntegrityError as IE:
                    db_session.rollback()
                    dup += 1
                except Exception:
                    db_session.rollback()
                    log.exception("Could not store %s", product.url)
                    errors += 1
        log.info("Done. success=%d duplicated=%d errors=%d", success, dup, errors)

    pd.DataFrame({'fail_item_id': fails}).to_csv('fails_new.csv')

if __name__ == "__main__":
    main()