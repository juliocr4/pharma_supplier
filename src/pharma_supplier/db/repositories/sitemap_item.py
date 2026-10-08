from sqlalchemy.orm import Session

from pharma_supplier.db.models.sitemap_item import SitemapItem
from pharma_supplier.schemas.sitemap_item import SitemapItemCreate


class SitemapItemRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: SitemapItemCreate) -> SitemapItem:
        sitemap = SitemapItem(**data.model_dump(mode="json"))
        self._session.add(sitemap)
        self._session.commit()
        self._session.refresh(sitemap)
        return sitemap

    def get(self, sitemap_id: int) -> SitemapItem | None:
        return self._session.get(SitemapItem, sitemap_id)