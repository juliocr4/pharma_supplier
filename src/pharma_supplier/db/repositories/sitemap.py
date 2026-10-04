from sqlalchemy.orm import Session

from pharma_supplier.db.models.sitemap import Sitemap
from pharma_supplier.schemas.sitemap import SitemapCreate


class SitemapRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: SitemapCreate) -> Sitemap:
        sitemap = Sitemap(**data.model_dump(mode="json"))
        self._session.add(sitemap)
        self._session.commit()
        self._session.refresh(sitemap)
        return sitemap

    def get(self, sitemap_id: int) -> Sitemap | None:
        return self._session.get(Sitemap, sitemap_id)