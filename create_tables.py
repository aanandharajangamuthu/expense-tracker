
from app.database.base import Base
from app.database.connection import engine
from app.models import User

# Create all registered database tables
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
