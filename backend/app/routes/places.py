from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.place import PlaceRead
from app.services import place as place_service

router = APIRouter(prefix="/places", tags=["places"])

@router.get("", response_model=list[PlaceRead])
def list_places(
    category_id: int | None = None,
    search: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return place_service.get_places(db, category_id, search, limit, offset)


@router.get("/{place_id}", response_model=PlaceRead)
def read_place(place_id: int, db: Session = Depends(get_db)):
    place = place_service.get_place(db, place_id)
    if place is None:
        raise HTTPException(status_code=404, detail="Place not found")
    return place