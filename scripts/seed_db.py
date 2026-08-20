"""Seed database script."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings
from app.db.database import Database
from app.db.seed import seed_database
from app.core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger("seed_db")


def main() -> None:
    settings = get_settings()
    logger.info(f"Seeding SQLite database at {settings.DATABASE_PATH}...")
    db = Database(db_path=settings.DATABASE_PATH)
    seed_database(db)
    logger.info("Database seeding complete!")


if __name__ == "__main__":
    main()
