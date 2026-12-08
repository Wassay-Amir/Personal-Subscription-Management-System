from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class Record(Base):
    """One subscription (Netflix, Spotify, ...) owned by a user."""

    __tablename__ = "records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    billing_cycle: Mapped[str] = mapped_column(String(20))  # weekly / monthly / yearly
    renewal_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active / cancelled / expired
    phone_enc: Mapped[str] = mapped_column(String(300))  # Fernet-encrypted phone number

    user: Mapped["User"] = relationship(back_populates="records")
