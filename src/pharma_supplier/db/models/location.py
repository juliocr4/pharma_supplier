from pharma_supplier.db.models.base import Base

from sqlalchemy import String, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from decimal import Decimal


class Location(Base):
    """
        Geographic location used by pharmaceutical suppliers.

        Maps to the ``pharma_supplier.locations`` table. Each row represents a
        single city/state/zip combination with its coordinates.

        Attributes
        ----------
        location_id : int
            Primary key. Auto-incrementing surrogate identifier.
        city : str
            City name. Maximum 100 characters.
        state : str
            State or province name. Maximum 100 characters.
        latitude : decimal.Decimal
            Latitude in decimal degrees, with 2 decimal places
            (``NUMERIC(10, 2)``).
        longitude : decimal.Decimal
            Longitude in decimal degrees, with 2 decimal places
            (``NUMERIC(10, 2)``).
        zipcode : int
            Postal code.

        Notes
        -----
        Table is created in the ``pharma_supplier`` schema.

        Latitude and longitude are stored with only two decimal places
        (roughly 1 km of precision). If you need finer accuracy, increase the
        scale of the ``Numeric`` columns.
    """

    __tablename__ = "locations"
    __table_args__ = (
        {"schema": "pharma_supplier"}
    )

    location_id: Mapped[int] = mapped_column(primary_key=True)
    city: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100))
    latitude: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    longitude: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    zipcode: Mapped[str] = mapped_column(String(10))