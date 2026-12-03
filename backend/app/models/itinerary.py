from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import User


class Itinerary(Base):
    __tablename__ = "itinerary"

    itinerary_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("app_user.user_id"))
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str | None] = mapped_column(Text)
    transport_mode: Mapped[str] = mapped_column(
        String(20), server_default=text("'walking'")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped[User] = relationship()
    stops: Mapped[list["ItineraryStop"]] = relationship(
        back_populates="itinerary",
        order_by="ItineraryStop.stop_order",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )