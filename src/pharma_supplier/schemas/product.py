from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from pydantic import BaseModel, ConfigDict, HttpUrl, field_validator


class ScrapedProductRaw(BaseModel):
    """Whatever the scraper extracted, no guarantees on quality."""
    sku: str | None = None
    name: str | None = None
    supplier_name: str | None = None
    price_text: str | None = None
    url: str | None = None


class ProductCreate(BaseModel):
    """Validated, normalized data — safe to persist."""
    model_config = ConfigDict(str_strip_whitespace=True)

    sku: str
    name: str
    supplier_name: str
    price: Decimal
    url: HttpUrl

    @field_validator("sku", "supplier_name", "name")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be empty")
        return v

    @field_validator("name")
    @classmethod
    def collapse_whitespace(cls, v: str) -> str:
        return re.sub(r"\s+", " ", v).strip()

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("price must be positive")
        return v

    @classmethod
    def from_raw(cls, raw: ScrapedProductRaw) -> "ProductCreate":
        """Parses and cleans a raw scrape into valid, typed data."""
        if not raw.price_text:
            raise ValueError("price_text is missing")
        digits = re.sub(r"[^\d.,]", "", raw.price_text).replace(",", "")
        try:
            price = Decimal(digits)
        except InvalidOperation as e:
            raise ValueError(f"cannot parse price from {raw.price_text!r}") from e

        return cls(
            sku=raw.sku or "",
            name=raw.name or "",
            supplier_name=raw.supplier_name or "",
            price=price,
            url=raw.url or "",
        )


class ProductUpdate(BaseModel):
    name: str | None = None
    price: Decimal | None = None


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # lets you build this from an ORM object

    id: int
    sku: str
    name: str
    supplier_name: str
    price: Decimal
    url: str