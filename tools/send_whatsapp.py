"""
WhatsApp delivery tool
Sends WhatsApp messages via Twilio API
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from twilio.rest import Client

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent))
from db_helper import get_db_connection

# Load environment variables
load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')

def format_digest_text(digest_text, keyword_list_name):
    """Format digest for WhatsApp (plain text with emojis)"""
    formatted = f"📰 *News Digest: {keyword_list_name}*\n\n"
    formatted += digest_text
    formatted += "\n\n_Sent by News Messenger_"
    return formatted

def send_whatsapp(phone_number, message):
    """
    Send a WhatsApp message via Twilio

    Args:
        phone_number: Phone number in format +1234567890
        message: Message text (max 1600 characters)

    Returns:
        Dictionary with success status and message
    """
    if not TWILIO_ACCOUNT_SID or TWILIO_ACCOUNT_SID == 'your_twilio_sid_here':
        raise ValueError("Twilio credentials not configured in .env file")

    if not TWILIO_AUTH_TOKEN or TWILIO_AUTH_TOKEN == 'your_twilio_token_here':
        raise ValueError("TWILIO_AUTH_TOKEN not configured in .env file")

    # Ensure phone number has whatsapp: prefix
    if not phone_number.startswith('whatsapp:'):
        phone_number = f'whatsapp:{phone_number}'

    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

        # Truncate message if too long
        if len(message) > 1600:
            message = message[:1597] + '...'

        message_obj = client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            body=message,
            to=phone_number
        )

        return {
            'success': True,
            'message': f'WhatsApp sent to {phone_number}',
            'sid': message_obj.sid
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def send_digest_whatsapp(customer_id, keyword_list_id, digest_text, keyword_list_name):
    """
    Send news digest to a customer via WhatsApp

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

    if not customer['whatsapp']:
        return {'success': False, 'error': 'Customer has no WhatsApp number'}

    formatted_message = format_digest_text(digest_text, keyword_list_name)
    result = send_whatsapp(customer['whatsapp'], formatted_message)

    # Log delivery
    log_delivery(customer_id, keyword_list_id, 'whatsapp', result)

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
    # Test WhatsApp sending
    if len(sys.argv) > 2:
        test_phone = sys.argv[1]
        test_message = sys.argv[2]

        result = send_whatsapp(test_phone, test_message)
        print(result)
    else:
        print("Usage: py send_whatsapp.py <phone_number> <message>")
        print("Example: py send_whatsapp.py +1234567890 'Test message'")
