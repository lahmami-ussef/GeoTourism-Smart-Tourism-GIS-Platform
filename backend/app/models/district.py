from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.city import City


class District(Base):
    __tablename__ = "district"

    district_id: Mapped[int] = mapped_column(primary_key=True)
    city_id: Mapped[int] = mapped_column(ForeignKey("city.city_id"))
    name: Mapped[str] = mapped_column(String(150))
    district_type: Mapped[str | None] = mapped_column(String(50))
    population: Mapped[int | None]
    boundary: Mapped[WKBElement] = mapped_column(
        Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=False)
    )

    city: Mapped[City] = relationship()