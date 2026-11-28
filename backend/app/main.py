from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

app = FastAPI(title="GeoTourism API", version="0.1.0")


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Checks the API and the PostgreSQL/PostGIS connection."""
    postgis = db.execute(text("SELECT PostGIS_Version()")).scalar()
    return {"status": "ok", "postgis": postgis}