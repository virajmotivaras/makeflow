from sqlalchemy import text

from app.database import engine


def run_startup_migrations():
    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE manufacturing_units "
                "ADD COLUMN IF NOT EXISTS production_api_url VARCHAR(200) DEFAULT ''"
            )
        )
        connection.execute(
            text(
                "ALTER TABLE manufacturing_units "
                "ADD COLUMN IF NOT EXISTS production_public_url VARCHAR(200) DEFAULT ''"
            )
        )
