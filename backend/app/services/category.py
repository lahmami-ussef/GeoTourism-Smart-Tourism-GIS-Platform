from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category


def get_all_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)).all())