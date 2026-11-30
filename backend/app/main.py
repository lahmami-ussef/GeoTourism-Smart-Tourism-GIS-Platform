from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routes import categories
from app.routes import places
# app.routes import  cities, districts   # to enable
# from app.routers import auth, users, itineraries    # to enable
# from app.routers import analysis                    # to enable

app = FastAPI(title="GeoTourism API", version="0.1.0")

# Allow the React frontend (dev servers) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(categories.router)
app.include_router(places.router)
# app.include_router(cities.router)
# app.include_router(districts.router)
# app.include_router(auth.router)
# app.include_router(users.router)
# app.include_router(itineraries.router)
# app.include_router(analysis.router)


@app.get("/health", tags=["health"])
def health(db: Session = Depends(get_db)):
    """Checks the API and the PostgreSQL/PostGIS connection."""
    postgis = db.execute(text("SELECT PostGIS_Version()")).scalar()
    return {"status": "ok", "postgis": postgis}