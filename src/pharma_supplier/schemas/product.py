from __future__ import annotations

import re
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, field_validator


class ProductCreate(BaseModel):
    """
    Validated payload for creating a product record.

    Represents the data scraped from a supplier's product page. Almost every
    field is optional because a page may omit any of them; only ``item_id``
    is required. Leading and trailing whitespace is stripped from all string
    fields.

    Attributes
    ----------
    item_id : int
        Identifier of the item this product belongs to.
    sku : str or None
        Supplier's stock-keeping unit. Must not be empty if provided.
    name : str or None
        Product name. Must not be empty if provided.
    supplier_name : str or None
        Name of the supplier selling the product. Must not be empty if
        provided.
    brand : str or None
        Brand or manufacturer name.
    price : float or None
        Listed price, expressed in ``currency``.
    currency : str or None
        Currency of ``price`` (e.g. ``"COP"``).
    url : str or None
        Address of the product page.
    availability : str or None
        Availability normalized to a schema.org value (e.g. ``"InStock"``).
    in_stock : bool or None
        Whether the product is in stock. ``None`` means the page did not
        say, which is different from ``False``.
    invima_segment : str or None
        INVIMA registration segment, if found on the page.
    invima_code : str or None
        INVIMA registration code, if found on the page.
    body_file : str or None
        Path to the file where the raw page body was stored.
    scraped_at : str or None
        Timestamp of the scrape.
    error : str or None
        Error message if scraping this product failed.

    Notes
    -----
    ``str_strip_whitespace=True`` is set in ``model_config``, so strings are
    stripped before validators run.

    See Also
    --------
    Product : ORM model this payload is persisted to.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    item_id: int
    sku: str | None = None
    name: str | None = None
    supplier_name: str | None = None
    brand: str | None = None
    price: float | None = None
    currency: str | None = None
    url: str | None = None
    availability: str | None = None  # normalized schema.org value, e.g. "InStock"
    in_stock: bool | None = None  # None = page didn't say
    invima_segment: str | None = None
    invima_code: str | None = None
    body_file: str | None = None
    scraped_at: str | None = None
    error: str | None = None

    @field_validator("sku", "supplier_name", "name")
    @classmethod
    def not_empty(cls, v: str) -> str | None:
        """
        Reject empty strings for identifying text fields.

        Parameters
        ----------
        v : str or None
            Value of the field being validated.

        Returns
        -------
        str or None
            The unchanged value. ``None`` is accepted.

        Raises
        ------
        ValueError
            If the value is an empty or whitespace-only string.
        """

        if v is None:
            return v
        if not v.strip():
            raise ValueError("must not be empty")
        return v

    @field_validator("name")
    @classmethod
    def collapse_whitespace(cls, v: str) -> str | None:
        """
        Replaces spaces that can contain multiple " " for a single one space.

        Parameters
        ----------
        v : str or None
            Value of the field being validated.

        Returns
        -------
        str or None
            The string with the whitespaces collapsed. ``None`` is accepted.

        Raises
        ------
        ValueError
            If the value is an empty or whitespace-only string.
        """

        if v is None:
            return v
        else:
            return re.sub(r"\s+", " ", v).strip()

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: Decimal) -> Decimal | None:
        """
        Validates tha the price is positive.

        Parameters
        ----------
        v : decimal.Decimal or None
            Value of the field being validated.

        Returns
        -------
        v or None
            The value in case it's positive or None. ``None`` is accepted.

        Raises
        ------
        ValueError
            If the price is negative or zero.
        """

        if v is None:
            return v
        if v <= 0:
            raise ValueError("price must be positive")
        return v


'''class ProductUpdate(BaseModel):
    """
    Validated payload for updating a product record.

    Attributes
    ----------
    name : str | None
        Products' new name.
    price : decimal.Decimal or None
        Product's new price.
    """
    
    name: str | None = None
    price: Decimal | None = None'''


'''class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # lets you build this from an ORM object

    id: int
    sku: str
    name: str
    supplier_name: str
    price: Decimal
    url: str'''