"""
Database initialization tool
Initializes SQLite database from schema.sql
"""
import sqlite3
import os
from pathlib import Path

def init_database(db_path=None):
    """Initialize database from schema file"""
    if db_path is None:
        # Default to .tmp directory per project conventions
        project_root = Path(__file__).parent.parent
        db_path = project_root / ".tmp" / "news_messenger.db"

    # Ensure .tmp directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Read schema file
    schema_path = Path(__file__).parent.parent / "sql" / "schema.sql"
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    # Create database and execute schema
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_sql)
        conn.commit()
        print(f"Database initialized successfully at: {db_path}")
        return str(db_path)
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    init_database()
