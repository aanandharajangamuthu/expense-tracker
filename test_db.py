
from sqlalchemy import text

from app.database.connection import engine


try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))

        print(result.scalar())
        print("Database connected successfully!")

except Exception as e:
    print(f"Database connection failed: {e}")

finally:
    engine.dispose()
