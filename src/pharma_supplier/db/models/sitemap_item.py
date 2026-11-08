from pharma_supplier.db.models.base import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, UniqueConstraint, ForeignKey


class SitemapItem(Base):
    """
        A single URL founded in the website's sitemap.

        Maps to the ``pharma_supplier.sitemap_items`` table. Each row represents a
        single URL in the sitemap, the majority are products sold by the store but
        there is also groups of products (categories) and some other routes or files.

        Attributes
        ----------
        item_id : int
            Primary key. Auto-incrementing surrogate identifier.
        sitemap_id : int
            The sitemap's id where the item was found.
        url : str
            URL pointing to the item founded in the sitemap.

        Notes
        -----
        Table is created in the ``pharma_supplier`` schema.
    """

    __tablename__ = "sitemap_items"
    __table_args__ = (
        UniqueConstraint("url", name="sitemap_item_unique_url"),
        {"schema": "pharma_supplier"}
    )

    item_id: Mapped[int] = mapped_column(primary_key=True)
    sitemap_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.sitemaps.sitemap_id"))
    website_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.websites.website_id"))
    url: Mapped[str] = mapped_column(String(512))
