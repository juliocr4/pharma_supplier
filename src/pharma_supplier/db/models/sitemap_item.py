from pharma_supplier.db.models.base import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, UniqueConstraint, ForeignKey


class SitemapItem(Base):
    __tablename__ = "sitemap_items"
    __table_args__ = (
        UniqueConstraint("url", name="sitemap_item_unique_url"),
        {"schema": "pharma_supplier"}
    )

    item_id: Mapped[int] = mapped_column(primary_key=True)
    sitemap_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.sitemaps.sitemap_id"))
    website_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.websites.website_id"))
    url: Mapped[str] = mapped_column(String(512))
