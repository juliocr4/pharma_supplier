from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass

class Website(Base):
    __tablename__ = "websites"
    __table_args__ = (
        UniqueConstraint("root_url", name="uq_root_url"),
        {"schema": "pharma_supplier"}
    )

    website_id: Mapped[int] = mapped_column(primary_key=True)
    root_url: Mapped[str] = mapped_column(String(512), index=True)
    verified_url: Mapped[str | None] = mapped_column(String(512), nullable = True)
    store_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class Product(Base):
    __tablename__ = "products"
    __table_args__ = (UniqueConstraint("sku", "supplier_name", name="uq_sku_supplier"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(64), index=True)
    name: Mapped[str] = mapped_column(String(256))
    supplier_name: Mapped[str] = mapped_column(String(128))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    url: Mapped[str] = mapped_column(String(512))
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )