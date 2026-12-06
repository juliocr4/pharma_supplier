from web_scraping.db.models.base import Base

from sqlalchemy import DateTime, Numeric, ForeignKey, func, Boolean, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime
from decimal import Decimal


class Product(Base):
    """
        Products sold by the online stores.

        Maps to the ``pharma_supplier.products`` table. Each row represents a
        single product in a single store together with its price, brand, sanitary register, etc.

        Attributes
        ----------
        product_id : int
            Primary key. Auto-incrementing surrogate identifier.
        item_id : int
            Foreign key with table sitemap_items.
        sku : str
            Product's SKU.
        name : str
            Product's name.
        supplier_name : str
            The supplier's name. i.e. The online store's name.
        brand : str
            Product's brand.
        price : decimal.Decimal
            Product's price.
        currency : str
            The currency in which the price is displayed.
        url : str
            Product's URL.
        availability : str
            Availability according to https://schema.org
            e.g. https://schema.org/InStock or https://schema.org/Discontinued.
        in_stock : bool
            If the product has stock or not.
        invima_code : str | None
            The product's sanitary register provided by the INVIMA.
        invima_segment : str | None
            The group that the product belongs to e.g. Medicaments (M), Medical Devices (DM).
        body_file : str
            File path to the file storing the HTML code when no INVIMA code was found to further debugging.
        scraped_at : datetime.datetime
            Date and time when the product was scraped.
        error : str
            Error message in case that the scraping process fails.

        Notes
        -----
        Table is created in the ``pharma_supplier`` schema.
    """

    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("root_url", name="uq_root_url"),
        {"schema": "scraping"}
    )

    product_id: Mapped[int] = mapped_column(primary_key=True)
    website_id: Mapped[int] = mapped_column(ForeignKey("pharma.websites.website_id"))
    sku: Mapped[str | None] = mapped_column(Text, nullable=True)
    store_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    supplier_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    brand: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(Text, nullable=True)
    root_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    availability: Mapped[str | None] = mapped_column(Text, nullable=True)  # normalized schema.org value, e.g. "InStock"
    in_stock: Mapped[bool | None] = mapped_column(Boolean, nullable=True)  # None = page didn't say
    register: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(Text, nullable = True)  # segment of the first code
    # body_file: Mapped[str] = mapped_column(Text)  # set only when NO code was found
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # error: Mapped[str] = mapped_column(Text)