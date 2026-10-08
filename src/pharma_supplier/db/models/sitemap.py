from pharma_supplier.db.models.base import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean, UniqueConstraint, ForeignKey


class Sitemap(Base):
    __tablename__ = "sitemaps"
    __table_args__ = (
        UniqueConstraint("url", name="sitemaps_url_unique"),
        {"schema": "pharma_supplier"}
    )

    sitemap_id: Mapped[int] = mapped_column(primary_key=True)
    website_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.websites.website_id"))
    url: Mapped[str] = mapped_column(String(512))
    founded_in_robots: Mapped[bool] = mapped_column(Boolean)