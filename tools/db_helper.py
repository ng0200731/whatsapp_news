"""
Database connection helper
Provides reusable database connection functionality
"""
import sqlite3
from pathlib import Path
from contextlib import contextmanager

def get_db_path():
    """Get the database file path"""
    project_root = Path(__file__).parent.parent
    return project_root / ".tmp" / "news_messenger.db"

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Enable column access by name
    try:
        yield conn
    finally:
        conn.close()
