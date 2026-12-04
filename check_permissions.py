
from sqlalchemy import text
from app.database.connection import engine

with engine.connect() as connection:
    result = connection.execute(
        text("""
            SELECT
                current_database(),
                current_user,
                current_schema(),
                has_schema_privilege(
                    current_user,
                    'public',
                    'USAGE'
                ),
                has_schema_privilege(
                    current_user,
                    'public',
                    'CREATE'
                )
        """)
    )

    print(result.fetchone())
