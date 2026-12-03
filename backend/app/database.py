# this file is responsable for connecting our application 
# to the database and managing sessions 
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings
# is sqlAlchemy object uses to communicate with our database 
engine = create_engine(settings.database_url, pool_pre_ping=True) 
# Create a session factory it creats sessions when ever the app needs them
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass

""" create a database session and provide it to a FastAPI endpoint."""
def get_db():
    
    db = SessionLocal() # Create a session 
    try:
        yield db # provide it to the FAST API endpoint 
    finally:
        db.close() # close the connection