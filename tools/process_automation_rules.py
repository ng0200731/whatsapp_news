"""
Automated delivery scheduler
Processes automation rules and sends news digests on schedule
"""
import os
import sys
import time
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent))

import db_automation_rule
import db_keyword_list
import db_customer
import db_group
import fetch_news
import summarize_articles
import send_email
import send_whatsapp
import send_line

# Load environment variables
load_dotenv()

def get_target_customers(rule):
    """
    Get list of customers for a rule based on target type

    Args:
        rule: Automation rule dictionary

    Returns:
        List of customer dictionaries
    """
    if rule['target_type'] == 'customer':
        customer = db_customer.get_customer(rule['target_id'])
        return [customer] if customer else []
    elif rule['target_type'] == 'group':
        return db_customer.get_customers_by_group(rule['target_id'])
    return []

def process_automation_rule(rule):
    """
    Process a single automation rule

    Args:
        rule: Automation rule dictionary

    Returns:
        Dictionary with processing results
    """
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Processing rule {rule['id']}")

    keyword_list = db_keyword_list.get_keyword_list(rule['keyword_list_id'])
    if not keyword_list:
        return {
            'success': False,
            'error': 'Keyword list not found',
            'rule_id': rule['id']
        }

    print(f"  Keyword list: {keyword_list['name']}")

    # Step 1: Fetch news
    print("  Fetching news...")
    fetch_result = fetch_news.fetch_and_save_news(rule['keyword_list_id'], days_back=1)

    if not fetch_result['success']:
        return {
            'success': False,
            'error': f"Failed to fetch news: {fetch_result['error']}",
            'rule_id': rule['id']
        }

    print(f"  Fetched {fetch_result['fetched']} articles, saved {fetch_result['saved']} new")

    # Step 2: Generate digest
    print("  Generating digest...")
    digest_result = summarize_articles.generate_digest_for_keyword_list(rule['keyword_list_id'])

    if not digest_result['success']:
        return {
            'success': False,
            'error': f"Failed to generate digest: {digest_result['error']}",
            'rule_id': rule['id']
        }

    digest_text = digest_result['digest']
    print(f"  Digest generated ({digest_result['article_count']} articles)")

    # Step 3: Get target customers
    customers = get_target_customers(rule)
    if not customers:
        return {
            'success': False,
            'error': 'No customers found for target',
            'rule_id': rule['id']
        }

    print(f"  Sending to {len(customers)} customers...")

    # Step 4: Send to each customer
    results = []
    for customer in customers:
        print(f"    → {customer['name']} ({customer['preferred_channel']})")

        if customer['preferred_channel'] == 'email':
            result = send_email.send_digest_email(
                customer['id'], rule['keyword_list_id'], digest_text, keyword_list['name']
            )
        elif customer['preferred_channel'] == 'whatsapp':
            result = send_whatsapp.send_digest_whatsapp(
                customer['id'], rule['keyword_list_id'], digest_text, keyword_list['name']
            )
        elif customer['preferred_channel'] == 'line':
            result = send_line.send_digest_line(
                customer['id'], rule['keyword_list_id'], digest_text, keyword_list['name']
            )
        else:
            result = {'success': False, 'error': 'Invalid channel'}

        results.append({
            'customer_id': customer['id'],
            'customer_name': customer['name'],
            **result
        })

        if result['success']:
            print(f"      ✓ Sent")
        else:
            print(f"      ✗ Failed: {result.get('error', 'Unknown error')}")

    # Step 5: Update last_sent_at
    db_automation_rule.update_last_sent(rule['id'])

    success_count = sum(1 for r in results if r['success'])
    failure_count = len(results) - success_count

    return {
        'success': True,
        'rule_id': rule['id'],
        'keyword_list_name': keyword_list['name'],
        'customers_sent': success_count,
        'customers_failed': failure_count,
        'results': results
    }

def run_scheduler_once():
    """
    Run scheduler once - check for due rules and process them

    Returns:
        Dictionary with execution summary
    """
    print(f"\n{'='*60}")
    print(f"Scheduler run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    # Get due automation rules
    due_rules = db_automation_rule.get_due_automation_rules()

    if not due_rules:
        print("No rules due for execution")
        return {
            'success': True,
            'rules_processed': 0,
            'message': 'No rules due'
        }

    print(f"Found {len(due_rules)} rules due for execution")

    results = []
    for rule in due_rules:
        try:
            result = process_automation_rule(rule)
            results.append(result)
        except Exception as e:
            print(f"  Error processing rule {rule['id']}: {e}")
            results.append({
                'success': False,
                'rule_id': rule['id'],
                'error': str(e)
            })

    success_count = sum(1 for r in results if r['success'])
    failure_count = len(results) - success_count

    print(f"\n{'='*60}")
    print(f"Summary: {success_count} rules succeeded, {failure_count} failed")
    print(f"{'='*60}\n")

    return {
        'success': True,
        'rules_processed': len(results),
        'rules_succeeded': success_count,
        'rules_failed': failure_count,
        'results': results
    }

def run_scheduler_continuous(interval_minutes=5):
    """
    Run scheduler continuously, checking every N minutes

    Args:
        interval_minutes: Minutes between checks (default: 5)
    """
    print(f"Starting continuous scheduler (checking every {interval_minutes} minutes)")
    print("Press Ctrl+C to stop\n")

    try:
        while True:
            run_scheduler_once()
            print(f"Sleeping for {interval_minutes} minutes...")
            time.sleep(interval_minutes * 60)
    except KeyboardInterrupt:
        print("\nScheduler stopped by user")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='News Messenger Automation Scheduler')
    parser.add_argument('--once', action='store_true', help='Run once and exit')
    parser.add_argument('--interval', type=int, default=5, help='Minutes between checks (default: 5)')

    args = parser.parse_args()

    if args.once:
        result = run_scheduler_once()
        sys.exit(0 if result['success'] else 1)
    else:
        run_scheduler_continuous(args.interval)
