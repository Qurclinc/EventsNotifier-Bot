import datetime as dt

from .base import Base
from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy.types import TIMESTAMP, String

class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_user_timestamp", "user_id", "timestamp"),
    )
    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    timestamp: Mapped[dt.datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(String(256), nullable=True)
    
    user: Mapped["User"] = relationship(back_populates="events")