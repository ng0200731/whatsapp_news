"""
News Messenger Web Application
Flask application for managing news keyword lists, customers, and automated delivery
"""
from flask import Flask, render_template, request, redirect, url_for, jsonify
from pathlib import Path
import sys

# Add tools directory to path for imports
tools_path = Path(__file__).parent / "tools"
sys.path.insert(0, str(tools_path))

import db_keyword_list
import db_customer
import db_group

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'

# Dashboard
@app.route('/')
def index():
    """Dashboard with overview"""
    keyword_lists = db_keyword_list.get_all_keyword_lists()
    customers = db_customer.get_all_customers()
    groups = db_group.get_all_groups()

    return render_template('index.html',
                         keyword_count=len(keyword_lists),
                         customer_count=len(customers),
                         group_count=len(groups))

# Keyword Lists
@app.route('/keywords')
def keywords():
    """List all keyword lists"""
    lists = db_keyword_list.get_all_keyword_lists()
    return render_template('keywords.html', lists=lists)

@app.route('/keywords/new')
def keywords_new():
    """Create new keyword list form"""
    return render_template('keywords_form.html', keyword_list=None)

@app.route('/keywords', methods=['POST'])
def keywords_create():
    """Save new keyword list"""
    name = request.form.get('name')
    query_text = request.form.get('query_text', '')
    auto_enabled = request.form.get('auto_enabled') == 'on'

    # For MVP, store simple text query as JSON
    query_json = {
        "type": "simple",
        "text": query_text
    }

    db_keyword_list.create_keyword_list(name, query_json, auto_enabled)
    return redirect(url_for('keywords'))

@app.route('/keywords/<int:list_id>/edit')
def keywords_edit(list_id):
    """Edit keyword list form"""
    keyword_list = db_keyword_list.get_keyword_list(list_id)
    if not keyword_list:
        return "Not found", 404
    return render_template('keywords_form.html', keyword_list=keyword_list)

@app.route('/keywords/<int:list_id>', methods=['POST'])
def keywords_update(list_id):
    """Update keyword list"""
    name = request.form.get('name')
    query_text = request.form.get('query_text', '')
    auto_enabled = request.form.get('auto_enabled') == 'on'

    query_json = {
        "type": "simple",
        "text": query_text
    }

    db_keyword_list.update_keyword_list(list_id, name, query_json, auto_enabled)
    return redirect(url_for('keywords'))

@app.route('/keywords/<int:list_id>/toggle', methods=['POST'])
def keywords_toggle(list_id):
    """Toggle auto enabled status"""
    db_keyword_list.toggle_auto_enabled(list_id)
    return redirect(url_for('keywords'))

@app.route('/keywords/<int:list_id>/delete', methods=['POST'])
def keywords_delete(list_id):
    """Delete keyword list"""
    db_keyword_list.delete_keyword_list(list_id)
    return redirect(url_for('keywords'))

# Customers
@app.route('/customers')
def customers():
    """List all customers"""
    customers_list = db_customer.get_all_customers()
    # Add group information to each customer
    for customer in customers_list:
        customer['groups'] = db_group.get_customer_groups(customer['id'])
    return render_template('customers.html', customers=customers_list)

@app.route('/customers/new')
def customers_new():
    """Create new customer form"""
    groups = db_group.get_all_groups()
    return render_template('customers_form.html', customer=None, groups=groups)

@app.route('/customers', methods=['POST'])
def customers_create():
    """Save new customer"""
    name = request.form.get('name')
    email = request.form.get('email')
    whatsapp = request.form.get('whatsapp')
    line_id = request.form.get('line_id')
    preferred_channel = request.form.get('preferred_channel')
    group_ids = request.form.getlist('groups')

    customer_id = db_customer.create_customer(
        name=name,
        email=email,
        whatsapp=whatsapp,
        line_id=line_id,
        preferred_channel=preferred_channel
    )

    # Set group memberships
    if group_ids:
        db_group.set_customer_groups(customer_id, [int(gid) for gid in group_ids])

    return redirect(url_for('customers'))

@app.route('/customers/<int:customer_id>/edit')
def customers_edit(customer_id):
    """Edit customer form"""
    customer = db_customer.get_customer(customer_id)
    if not customer:
        return "Not found", 404
    groups = db_group.get_all_groups()
    customer_groups = db_group.get_customer_groups(customer_id)
    customer['group_ids'] = [g['id'] for g in customer_groups]
    return render_template('customers_form.html', customer=customer, groups=groups)

@app.route('/customers/<int:customer_id>', methods=['POST'])
def customers_update(customer_id):
    """Update customer"""
    name = request.form.get('name')
    email = request.form.get('email')
    whatsapp = request.form.get('whatsapp')
    line_id = request.form.get('line_id')
    preferred_channel = request.form.get('preferred_channel')
    group_ids = request.form.getlist('groups')

    db_customer.update_customer(
        customer_id=customer_id,
        name=name,
        email=email,
        whatsapp=whatsapp,
        line_id=line_id,
        preferred_channel=preferred_channel
    )

    # Update group memberships
    db_group.set_customer_groups(customer_id, [int(gid) for gid in group_ids])

    return redirect(url_for('customers'))

@app.route('/customers/<int:customer_id>/delete', methods=['POST'])
def customers_delete(customer_id):
    """Delete customer"""
    db_customer.delete_customer(customer_id)
    return redirect(url_for('customers'))

# Groups
@app.route('/groups')
def groups():
    """List all groups with member counts"""
    groups_list = db_group.get_all_groups()
    for group in groups_list:
        members = db_customer.get_customers_by_group(group['id'])
        group['member_count'] = len(members)
    return render_template('groups.html', groups=groups_list)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
