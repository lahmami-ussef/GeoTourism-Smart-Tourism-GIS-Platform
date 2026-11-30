from sqlalchemy import ForeignKey, SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.itinerary import Itinerary
from app.models.place import Place


class ItineraryStop(Base):
    __tablename__ = "itinerary_stop"

    itinerary_id: Mapped[int] = mapped_column(
        ForeignKey("itinerary.itinerary_id"), primary_key=True
    )
    stop_order: Mapped[int] = mapped_column(
        SmallInteger, primary_key=True, autoincrement=False
    )
    place_id: Mapped[int] = mapped_column(ForeignKey("place.place_id"))
    planned_duration_min: Mapped[int | None] = mapped_column(SmallInteger)
    notes: Mapped[str | None] = mapped_column(Text)

    itinerary: Mapped[Itinerary] = relationship(back_populates="stops")
    place: Mapped[Place] = relationship()