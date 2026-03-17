"""
Keyword list database operations
CRUD operations for keyword_lists table
"""
import json
from datetime import datetime
from db_helper import get_db_connection

def create_keyword_list(name, query_json, auto_enabled=False):
    """Create a new keyword list"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO keyword_lists (name, query_json, auto_enabled)
            VALUES (?, ?, ?)
        """, (name, json.dumps(query_json), 1 if auto_enabled else 0))
        conn.commit()
        return cursor.lastrowid

def get_keyword_list(list_id):
    """Get a keyword list by ID"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM keyword_lists WHERE id = ?", (list_id,))
        row = cursor.fetchone()
        if row:
            return {
                'id': row['id'],
                'name': row['name'],
                'query_json': json.loads(row['query_json']),
                'auto_enabled': bool(row['auto_enabled']),
                'created_at': row['created_at'],
                'updated_at': row['updated_at']
            }
        return None

def get_all_keyword_lists():
    """Get all keyword lists"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM keyword_lists ORDER BY created_at DESC")
        rows = cursor.fetchall()
        return [{
            'id': row['id'],
            'name': row['name'],
            'query_json': json.loads(row['query_json']),
            'auto_enabled': bool(row['auto_enabled']),
            'created_at': row['created_at'],
            'updated_at': row['updated_at']
        } for row in rows]

def update_keyword_list(list_id, name=None, query_json=None, auto_enabled=None):
    """Update a keyword list"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        updates = []
        params = []

        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if query_json is not None:
            updates.append("query_json = ?")
            params.append(json.dumps(query_json))
        if auto_enabled is not None:
            updates.append("auto_enabled = ?")
            params.append(1 if auto_enabled else 0)

        if updates:
            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(list_id)

            sql = f"UPDATE keyword_lists SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount > 0
        return False

def delete_keyword_list(list_id):
    """Delete a keyword list"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM keyword_lists WHERE id = ?", (list_id,))
        conn.commit()
        return cursor.rowcount > 0

def toggle_auto_enabled(list_id):
    """Toggle auto_enabled status"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE keyword_lists
            SET auto_enabled = NOT auto_enabled,
                updated_at = ?
            WHERE id = ?
        """, (datetime.now().isoformat(), list_id))
        conn.commit()
        return cursor.rowcount > 0
