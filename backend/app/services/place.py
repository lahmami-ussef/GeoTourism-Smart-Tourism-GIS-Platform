from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Place


"""
SELECT *
FROM place
LEFT JOIN category
ON place.category_id = category.category_id;"""

def _base_query():
    # The geometry is not JSON-friendly: PostGIS extracts lat/lon for us.
    return select(
        Place,
        func.ST_Y(Place.location).label("lat"),
        func.ST_X(Place.location).label("lon"),
    ).options(joinedload(Place.category))


def _attach_coordinates(rows) -> list[Place]:
    places = []
    for place, lat, lon in rows:
        place.latitude = lat
        place.longitude = lon
        places.append(place) # add the place to the list
    return places


def get_places(
    db: Session, # database session to execute queries
    category_id: int | None = None, # filter by category
    search: str | None = None,#optional
    limit: int = 50, # max results 
    offset: int = 0,
) -> list[Place]:

    stmt = _base_query().where(Place.is_active.is_(True))
    if category_id is not None:
        stmt = stmt.where(Place.category_id == category_id)
    if search:
        stmt = stmt.where(Place.name.ilike(f"%{search}%"))
    stmt = stmt.order_by(Place.name).limit(limit).offset(offset)
    return _attach_coordinates(db.execute(stmt).all())


def get_place(db: Session, place_id: int) -> Place | None:
    row = db.execute(_base_query().where(Place.place_id == place_id)).first()
    if row is None:
        return None
    return _attach_coordinates([row])[0]