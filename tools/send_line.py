"""
Line delivery tool
Sends Line messages via Line Messaging API
"""
import os
import sys
import requests
from pathlib import Path
from dotenv import load_dotenv

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent))
from db_helper import get_db_connection

# Load environment variables
load_dotenv()

LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
LINE_API_URL = 'https://api.line.me/v2/bot/message/push'

def format_digest_text(digest_text, keyword_list_name):
    """Format digest for Line (plain text)"""
    formatted = f"📰 News Digest: {keyword_list_name}\n\n"
    formatted += digest_text
    formatted += "\n\nSent by News Messenger"
    return formatted

def send_line(user_id, message):
    """
    Send a Line message via Line Messaging API

    Args:
        user_id: Line user ID
        message: Message text (max 5000 characters)

    Returns:
        Dictionary with success status and message
    """
    if not LINE_CHANNEL_ACCESS_TOKEN or LINE_CHANNEL_ACCESS_TOKEN == 'your_line_token_here':
        raise ValueError("Line credentials not configured in .env file")

    # Truncate message if too long
    if len(message) > 5000:
        message = message[:4997] + '...'

    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {LINE_CHANNEL_ACCESS_TOKEN}'
    }

    payload = {
        'to': user_id,
        'messages': [
            {
                'type': 'text',
                'text': message
            }
        ]
    }

    try:
        response = requests.post(LINE_API_URL, headers=headers, json=payload, timeout=10)
        response.raise_for_status()

        return {
            'success': True,
            'message': f'Line message sent to {user_id}'
        }

    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': str(e)
        }

def send_digest_line(customer_id, keyword_list_id, digest_text, keyword_list_name):
    """
    Send news digest to a customer via Line

    Args:
        customer_id: Customer ID
        keyword_list_id: Keyword list ID
        digest_text: Digest content
        keyword_list_name: Name of keyword list

    Returns:
        Dictionary with success status
    """
    import db_customer

    customer = db_customer.get_customer(customer_id)
    if not customer:
        return {'success': False, 'error': 'Customer not found'}

    if not customer['line_id']:
        return {'success': False, 'error': 'Customer has no Line ID'}

    formatted_message = format_digest_text(digest_text, keyword_list_name)
    result = send_line(customer['line_id'], formatted_message)

    # Log delivery
    log_delivery(customer_id, keyword_list_id, 'line', result)

    return result

def log_delivery(customer_id, keyword_list_id, channel, result):
    """Log delivery attempt to database"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO delivery_logs
            (customer_id, keyword_list_id, channel, status, error_message)
            VALUES (?, ?, ?, ?, ?)
        """, (
            customer_id,
            keyword_list_id,
            channel,
            'sent' if result['success'] else 'failed',
            result.get('error', None)
        ))
        conn.commit()

if __name__ == "__main__":
    # Test Line sending
    if len(sys.argv) > 2:
        test_user_id = sys.argv[1]
        test_message = sys.argv[2]

        result = send_line(test_user_id, test_message)
        print(result)
    else:
        print("Usage: py send_line.py <user_id> <message>")
        print("Example: py send_line.py U1234567890abcdef 'Test message'")
