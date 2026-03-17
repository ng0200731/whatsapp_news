"""
Customer group database operations
CRUD operations for customer_groups and customer_group_memberships tables
"""
from db_helper import get_db_connection

def get_all_groups():
    """Get all customer groups"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customer_groups ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]

def get_group(group_id):
    """Get a group by ID"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customer_groups WHERE id = ?", (group_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

def get_group_by_name(name):
    """Get a group by name"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customer_groups WHERE name = ?", (name,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

def add_customer_to_group(customer_id, group_id):
    """Add a customer to a group"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO customer_group_memberships (customer_id, group_id)
                VALUES (?, ?)
            """, (customer_id, group_id))
            conn.commit()
            return True
        except Exception:
            # Duplicate membership or constraint violation
            return False

def remove_customer_from_group(customer_id, group_id):
    """Remove a customer from a group"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM customer_group_memberships
            WHERE customer_id = ? AND group_id = ?
        """, (customer_id, group_id))
        conn.commit()
        return cursor.rowcount > 0

def get_customer_groups(customer_id):
    """Get all groups a customer belongs to"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT g.* FROM customer_groups g
            JOIN customer_group_memberships cgm ON g.id = cgm.group_id
            WHERE cgm.customer_id = ?
            ORDER BY g.name
        """, (customer_id,))
        return [dict(row) for row in cursor.fetchall()]

def set_customer_groups(customer_id, group_ids):
    """Set all groups for a customer (replaces existing memberships)"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Remove all existing memberships
        cursor.execute("DELETE FROM customer_group_memberships WHERE customer_id = ?", (customer_id,))
        # Add new memberships
        for group_id in group_ids:
            cursor.execute("""
                INSERT INTO customer_group_memberships (customer_id, group_id)
                VALUES (?, ?)
            """, (customer_id, group_id))
        conn.commit()
        return True
