from pharma_supplier.db.models.base import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean, UniqueConstraint, ForeignKey


class Sitemap(Base):
    """
        The map of the website, usually a .xml file.

        Maps to the ``pharma_supplier.sitemaps`` table. Each row represents a
        single sitemap, a single website can have several sitemaps.
        The URL of the website's map is searched in the robots.txt file and in
        the case no one is found, it's guessed at /sitemap.xml", and "/sitemap_index.xml

        Attributes
        ----------
        sitemap_id : int
            Primary key. Auto-incrementing surrogate identifier.
        website_id : int
            The website's id that the sitemap belongs to.
        url : str
            URL pointing to the sitemap (founded in robots.txt or guesses).
        founded_in_robots : bool
            If the sitemap's URL comes from the robots.txt or from guessing.

        Notes
        -----
        Table is created in the ``pharma_supplier`` schema.
    """

    __tablename__ = "sitemaps"
    __table_args__ = (
        UniqueConstraint("url", name="sitemaps_url_unique"),
        {"schema": "pharma_supplier"}
    )

    sitemap_id: Mapped[int] = mapped_column(primary_key=True)
    website_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.websites.website_id"))
    url: Mapped[str] = mapped_column(String(512))
    founded_in_robots: Mapped[bool] = mapped_column(Boolean)