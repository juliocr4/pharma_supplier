from pharma_supplier.db.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, String, Integer, Boolean, Text, func, ForeignKey

from datetime import datetime



class Robot(Base):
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