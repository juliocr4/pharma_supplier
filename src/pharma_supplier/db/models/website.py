from pharma_supplier.db.models.base import Base

from sqlalchemy import DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime



class Website(Base):
    """
        Root URL of the stores found by the EXA scraping API.

        Maps to the ``pharma_supplier.websites`` table. Each row represents a
        single website.

        Attributes
        ----------
        website_id : int
            Primary key. Auto-incrementing surrogate identifier.
        root_url : str
            The root website's root URL found by EXA.
        store_name : str
            Store's name founded by EXA.
        scraped_at : datetime.datetime
            Date and time at which the website was scraped.
        city : str
            The city where the store is located in case it has a physical location.
        state : str
            State or department to which the city belongs to.

        Notes
        -----
        Table is created in the ``pharma_supplier`` schema..
    """

    __tablename__ = "websites"
    __table_args__ = (
        UniqueConstraint("root_url", name="uq_root_url"),
        {"schema": "pharma_supplier"}
    )

    website_id: Mapped[int] = mapped_column(primary_key=True)
    root_url: Mapped[str] = mapped_column(String(512), index=True)
    store_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    city: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(100))