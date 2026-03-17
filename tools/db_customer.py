"""
Customer database operations
CRUD operations for customers table
"""
from datetime import datetime
from db_helper import get_db_connection

def create_customer(name, preferred_channel, email=None, whatsapp=None, line_id=None, wechat_id=None):
    """Create a new customer"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO customers (name, email, whatsapp, line_id, wechat_id, preferred_channel)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, whatsapp, line_id, wechat_id, preferred_channel))
        conn.commit()
        return cursor.lastrowid

def get_customer(customer_id):
    """Get a customer by ID"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

def get_all_customers():
    """Get all customers"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]

def update_customer(customer_id, name=None, email=None, whatsapp=None, line_id=None, wechat_id=None, preferred_channel=None):
    """Update a customer"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        updates = []
        params = []

        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if email is not None:
            updates.append("email = ?")
            params.append(email)
        if whatsapp is not None:
            updates.append("whatsapp = ?")
            params.append(whatsapp)
        if line_id is not None:
            updates.append("line_id = ?")
            params.append(line_id)
        if wechat_id is not None:
            updates.append("wechat_id = ?")
            params.append(wechat_id)
        if preferred_channel is not None:
            updates.append("preferred_channel = ?")
            params.append(preferred_channel)

        if updates:
            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(customer_id)

            sql = f"UPDATE customers SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount > 0
        return False

def delete_customer(customer_id):
    """Delete a customer"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
        conn.commit()
        return cursor.rowcount > 0

def get_customers_by_group(group_id):
    """Get all customers in a specific group"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.* FROM customers c
            JOIN customer_group_memberships cgm ON c.id = cgm.customer_id
            WHERE cgm.group_id = ?
            ORDER BY c.name
        """, (group_id,))
        return [dict(row) for row in cursor.fetchall()]
