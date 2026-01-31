from .base import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Integer, String
from typing import List

class User(Base):
    __tablename__ = "users"
    
    user_id: Mapped[str] = mapped_column(String(16), nullable=False, unique=True) # Telegram ID
    usertag: Mapped[str] = mapped_column(String(32), nullable=True)
    utc_offset: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    events_amount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    events: Mapped[List["Event"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )