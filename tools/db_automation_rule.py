"""
Automation rule database operations
CRUD operations for automation_rules table
"""
from datetime import datetime
from db_helper import get_db_connection

def create_automation_rule(keyword_list_id, target_type, target_id, frequency, send_time, active=True):
    """
    Create a new automation rule

    Args:
        keyword_list_id: ID of keyword list
        target_type: 'group' or 'customer'
        target_id: ID of group or customer
        frequency: 'daily', 'weekly', 'monthly'
        send_time: Time in HH:MM format
        active: Whether rule is active

    Returns:
        ID of created rule
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO automation_rules
            (keyword_list_id, target_type, target_id, frequency, send_time, active)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (keyword_list_id, target_type, target_id, frequency, send_time, 1 if active else 0))
        conn.commit()
        return cursor.lastrowid

def get_automation_rule(rule_id):
    """Get an automation rule by ID"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM automation_rules WHERE id = ?", (rule_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

def get_all_automation_rules():
    """Get all automation rules"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                ar.*,
                kl.name as keyword_list_name,
                CASE
                    WHEN ar.target_type = 'group' THEN cg.name
                    WHEN ar.target_type = 'customer' THEN c.name
                END as target_name
            FROM automation_rules ar
            JOIN keyword_lists kl ON ar.keyword_list_id = kl.id
            LEFT JOIN customer_groups cg ON ar.target_type = 'group' AND ar.target_id = cg.id
            LEFT JOIN customers c ON ar.target_type = 'customer' AND ar.target_id = c.id
            ORDER BY ar.created_at DESC
        """)
        return [dict(row) for row in cursor.fetchall()]

def get_active_automation_rules():
    """Get all active automation rules"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM automation_rules
            WHERE active = 1
            ORDER BY send_time
        """)
        return [dict(row) for row in cursor.fetchall()]

def get_due_automation_rules():
    """
    Get automation rules that are due for execution

    Returns rules where:
    - Active = 1
    - last_sent_at is NULL OR last execution was before the next scheduled time
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        now = datetime.now()
        current_time = now.strftime('%H:%M')
        current_date = now.strftime('%Y-%m-%d')

        cursor.execute("""
            SELECT * FROM automation_rules
            WHERE active = 1
            AND send_time <= ?
            AND (
                last_sent_at IS NULL
                OR (
                    frequency = 'daily' AND DATE(last_sent_at) < ?
                )
                OR (
                    frequency = 'weekly' AND DATE(last_sent_at) < DATE(?, '-7 days')
                )
                OR (
                    frequency = 'monthly' AND DATE(last_sent_at) < DATE(?, '-30 days')
                )
            )
        """, (current_time, current_date, current_date, current_date))
        return [dict(row) for row in cursor.fetchall()]

def update_automation_rule(rule_id, keyword_list_id=None, target_type=None, target_id=None,
                           frequency=None, send_time=None, active=None):
    """Update an automation rule"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        updates = []
        params = []

        if keyword_list_id is not None:
            updates.append("keyword_list_id = ?")
            params.append(keyword_list_id)
        if target_type is not None:
            updates.append("target_type = ?")
            params.append(target_type)
        if target_id is not None:
            updates.append("target_id = ?")
            params.append(target_id)
        if frequency is not None:
            updates.append("frequency = ?")
            params.append(frequency)
        if send_time is not None:
            updates.append("send_time = ?")
            params.append(send_time)
        if active is not None:
            updates.append("active = ?")
            params.append(1 if active else 0)

        if updates:
            params.append(rule_id)
            sql = f"UPDATE automation_rules SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount > 0
        return False

def toggle_automation_rule(rule_id):
    """Toggle active status of an automation rule"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE automation_rules
            SET active = NOT active
            WHERE id = ?
        """, (rule_id,))
        conn.commit()
        return cursor.rowcount > 0

def update_last_sent(rule_id):
    """Update last_sent_at timestamp for a rule"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE automation_rules
            SET last_sent_at = ?
            WHERE id = ?
        """, (datetime.now().isoformat(), rule_id))
        conn.commit()
        return cursor.rowcount > 0

def delete_automation_rule(rule_id):
    """Delete an automation rule"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM automation_rules WHERE id = ?", (rule_id,))
        conn.commit()
        return cursor.rowcount > 0

def get_rules_by_keyword_list(keyword_list_id):
    """Get all rules for a specific keyword list"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM automation_rules
            WHERE keyword_list_id = ?
            ORDER BY created_at DESC
        """, (keyword_list_id,))
        return [dict(row) for row in cursor.fetchall()]

def get_rules_by_target(target_type, target_id):
    """Get all rules for a specific target (group or customer)"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM automation_rules
            WHERE target_type = ? AND target_id = ?
            ORDER BY created_at DESC
        """, (target_type, target_id))
        return [dict(row) for row in cursor.fetchall()]
