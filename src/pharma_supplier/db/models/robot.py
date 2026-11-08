from pharma_supplier.db.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, String, Integer, Boolean, Text, func, ForeignKey

from datetime import datetime



class Robot(Base):
    """
        The robots.txt file of the websites.
        The URL for robots.txt is guessed at https:www.website_url/robots.txt
        and http:website_url/robots.txt

        Maps to the ``pharma_supplier.robots`` table. Each row represents a
        single robots.txt file.

        Attributes
        ----------
        robot_id : int
            Primary key. Auto-incrementing surrogate identifier.
        website_id : str
            The id of the website, Foreign key with pharma_supplier.websites.website_id.
        url : str
            The URL guessed for the robots.txt. ttps:www.website_url/robots.txt or http:website_url/robots.txt
        found_robots : bool
            If a robots.txt was found.
        filename : str
            The name of the file inside robots/ storing the robots.txt in case isn't found.
        status_code : str
            HTTP code of the request.
        error : str
            Error message in case the request fails.
        scraped_at : str
            Date and time when the product was scraped.

        Notes
        -----
        Table is created in the ``pharma_supplier`` schema.
    """

    __tablename__ = "robots"
    __table_args__ = (
        {"schema": "pharma_supplier"}
    )

    robot_id: Mapped[int] = mapped_column(primary_key=True)
    website_id: Mapped[int] = mapped_column(Integer, ForeignKey("pharma_supplier.websites.website_id"))
    url: Mapped[str] = mapped_column(String(512), index=True)
    found_robots: Mapped[bool] = mapped_column(Boolean)
    filename: Mapped[str] = mapped_column(String(512))
    status_code: Mapped[int] = mapped_column(Integer)
    error: Mapped[str] = mapped_column(Text)
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())