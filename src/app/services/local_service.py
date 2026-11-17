from sqlalchemy import select, text

from src.datos_abiertos.db.models import CumVigente
from src.connection import DatabaseConnection

SEARCH_SQL = text("""
    SELECT cv.*,
           ts_rank(cv.search_tsv, q) + similarity(cv.producto, CAST(:query AS text)) AS score
    FROM datos_abiertos.cum_vigentes cv,
         websearch_to_tsquery('spanish', CAST(:query AS text)) q
    WHERE cv.search_tsv @@ q
       OR cv.producto % CAST(:query AS text)
    ORDER BY score DESC
    LIMIT :limit
""")


def search_items(query: str, limit: int = 10) -> list[CumVigente]:
    items = []
    with DatabaseConnection() as db:
        db.connect()
        db_session = db.session()
        stmt = select(CumVigente).from_statement(SEARCH_SQL).params(query=query, limit=limit)
        items = list(db_session.scalars(stmt))
    return items