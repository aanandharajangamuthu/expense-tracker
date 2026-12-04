
from sqlalchemy import create_engine

from app.core.config import settings


# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=True,
    pool_pre_ping=True
)
