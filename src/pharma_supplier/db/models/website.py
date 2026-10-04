from pharma_supplier.db.models.base import Base

from sqlalchemy import DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from datetime import datetime



class Website(Base):
    __tablename__ = "websites"
    __table_args__ = (
        UniqueConstraint("root_url", name="uq_root_url"),
        {"schema": "pharma_supplier"}
    )

    website_id: Mapped[int] = mapped_column(primary_key=True)
    root_url: Mapped[str] = mapped_column(String(512), index=True)
    store_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())