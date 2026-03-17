# News Messenger Web Application - Implementation Plan

*Created: 2026-03-17*

## Overview

A web application that automatically fetches news based on keyword searches, summarizes content, and delivers personalized digests to customers via multiple messaging channels (email, WhatsApp, Line).

## Tech Stack

### Backend
- **Framework**: Flask (lightweight, perfect for single-user app)
- **Database**: SQLite with `sqlite3` module
- **Task Scheduler**: APScheduler (Python-based cron alternative)
- **API Client**: `requests` library

### Frontend
- **UI Design**: Pencil MCP (Andirio version) for mockups
- **Framework**: HTMX + Alpine.js (minimal JS, server-driven)
- **Styling**: Minimal black & white CSS (per project conventions)

### External Services
- **News API**: NewsAPI.org (free tier: 100 requests/day)
- **Summarization**: Claude API (Anthropic SDK)
- **Email**: SMTP (Gmail or custom)
- **WhatsApp**: Twilio WhatsApp API
- **Line**: Line Messaging API

## Database Schema

### Tables

#### `keyword_lists`
```sql
CREATE TABLE keyword_lists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    query_json TEXT NOT NULL,  -- JSON structure for complex queries
    auto_enabled INTEGER DEFAULT 0,  -- 0=manual, 1=auto
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `customers`
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    whatsapp TEXT,
    line_id TEXT,
    wechat_id TEXT,  -- Future use
    preferred_channel TEXT NOT NULL,  -- 'email', 'whatsapp', 'line'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `customer_groups`
```sql
CREATE TABLE customer_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,  -- 'VIP', 'potential', 'fresh', 'present'
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `customer_group_memberships`
```sql
CREATE TABLE customer_group_memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (group_id) REFERENCES customer_groups(id) ON DELETE CASCADE,
    UNIQUE(customer_id, group_id)
);
```

#### `automation_rules`
```sql
CREATE TABLE automation_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword_list_id INTEGER NOT NULL,
    target_type TEXT NOT NULL,  -- 'group' or 'customer'
    target_id INTEGER NOT NULL,  -- group_id or customer_id
    frequency TEXT NOT NULL,  -- 'daily', 'weekly', 'monthly'
    send_time TEXT NOT NULL,  -- HH:MM format
    last_sent_at TIMESTAMP,
    active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_list_id) REFERENCES keyword_lists(id) ON DELETE CASCADE
);
```

#### `news_articles`
```sql
CREATE TABLE news_articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword_list_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    source TEXT,
    published_at TIMESTAMP,
    content TEXT,
    summary TEXT,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_list_id) REFERENCES keyword_lists(id) ON DELETE CASCADE
);
```

#### `delivery_logs`
```sql
CREATE TABLE delivery_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    keyword_list_id INTEGER NOT NULL,
    channel TEXT NOT NULL,
    status TEXT NOT NULL,  -- 'sent', 'failed', 'pending'
    error_message TEXT,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (keyword_list_id) REFERENCES keyword_lists(id) ON DELETE CASCADE
);
```

## Query JSON Structure

For complex keyword searches, store as JSON:

```json
{
  "operator": "AND",
  "conditions": [
    {
      "type": "keyword",
      "value": "artificial intelligence",
      "fuzzy": true
    },
    {
      "operator": "OR",
      "conditions": [
        {"type": "keyword", "value": "machine learning"},
        {"type": "keyword", "value": "deep learning"}
      ]
    },
    {
      "type": "NOT",
      "condition": {"type": "keyword", "value": "cryptocurrency"}
    }
  ]
}
```

Supported operators: AND, OR, NOT, proximity (NEAR)

## Python Tools (`tools/`)

### Database Tools
- `db_init.py` - Initialize database from schema
- `db_keyword_list.py` - CRUD for keyword lists
- `db_customer.py` - CRUD for customers
- `db_group.py` - CRUD for groups and memberships
- `db_automation_rule.py` - CRUD for automation rules
- `db_news_article.py` - CRUD for news articles
- `db_delivery_log.py` - CRUD for delivery logs

### News Fetching
- `fetch_news.py` - Fetch news from NewsAPI based on query JSON
  - Input: keyword_list_id
  - Output: List of articles saved to database
  - Handles query JSON parsing and API pagination

### Summarization
- `summarize_articles.py` - Summarize articles using Claude API
  - Input: List of article IDs
  - Output: Individual summaries + combined digest
  - Two modes: per-article summary, multi-article digest

### Message Delivery
- `send_email.py` - Send email via SMTP
  - Input: recipient, subject, body (HTML)
  - Output: Success/failure status

- `send_whatsapp.py` - Send WhatsApp message via Twilio
  - Input: phone number, message text
  - Output: Success/failure status

- `send_line.py` - Send Line message via Line Messaging API
  - Input: Line user ID, message text
  - Output: Success/failure status

### Orchestration
- `process_automation_rules.py` - Main scheduler script
  - Checks all active automation rules
  - Fetches news for due keyword lists
  - Summarizes articles
  - Sends to customers based on rules
  - Logs delivery status

## Workflows (`workflows/`)

### `create_keyword_list.md`
1. User provides list name
2. User builds query using visual query builder
3. System validates query structure
4. Save to database
5. Optionally: run test fetch to preview results

### `add_customer.md`
1. User provides customer details (name, contact info)
2. User selects preferred channel
3. User assigns to groups
4. Validate contact info format
5. Save to database

### `configure_automation_rule.md`
1. User selects keyword list
2. User selects target (group or individual customer)
3. User sets frequency (daily/weekly/monthly) and time
4. System validates no conflicts
5. Save rule and activate

### `manual_news_send.md`
1. User selects keyword list
2. System fetches latest news
3. System generates summaries
4. User previews digest
5. User selects recipients
6. System sends and logs delivery

### `run_automated_delivery.md`
1. Scheduler triggers at configured intervals
2. System queries active automation rules due for execution
3. For each rule:
   - Fetch news for keyword list
   - Generate summaries
   - Resolve target customers (expand groups)
   - Send via preferred channels
   - Log delivery status
4. Update `last_sent_at` timestamps

## Web Application Structure

### Routes (`app.py`)

```
GET  /                          # Dashboard
GET  /keywords                  # List keyword lists
GET  /keywords/new              # Create keyword list form
POST /keywords                  # Save keyword list
GET  /keywords/<id>/edit        # Edit keyword list
POST /keywords/<id>/toggle      # Toggle auto on/off
GET  /keywords/<id>/preview     # Preview news results

GET  /customers                 # List customers
GET  /customers/new             # Add customer form
POST /customers                 # Save customer
GET  /customers/<id>/edit       # Edit customer

GET  /groups                    # List groups
POST /groups                    # Create group
POST /groups/<id>/members       # Add customer to group

GET  /rules                     # List automation rules
GET  /rules/new                 # Create rule form
POST /rules                     # Save rule
POST /rules/<id>/toggle         # Activate/deactivate

GET  /send                      # Manual send interface
POST /send/preview              # Preview digest
POST /send/execute              # Execute manual send

GET  /logs                      # Delivery logs
```

### UI Screens (Pencil MCP Designs)

1. **Dashboard** - Overview cards: total customers, active rules, recent deliveries
2. **Keyword Lists** - Table with name, query preview, auto toggle, actions
3. **Query Builder** - Visual interface for AND/OR/NOT conditions
4. **Customer List** - Table with name, groups, preferred channel, actions
5. **Customer Form** - Input fields for contact details, group checkboxes
6. **Automation Rules** - Table showing keyword list → target → frequency
7. **Manual Send** - Select keyword list, preview digest, select recipients
8. **Delivery Logs** - Filterable table of sent messages with status

## Implementation Phases

### Phase 1: Foundation (MVP)
1. Database schema setup (`sql/schema.sql`)
2. Database CRUD tools
3. Basic Flask app with routes
4. Keyword list management (simple text search only)
5. Customer management
6. Manual news fetch and email delivery

### Phase 2: Automation
1. Visual query builder for complex searches
2. Automation rules configuration
3. APScheduler integration
4. Automated delivery workflow
5. Delivery logging and monitoring

### Phase 3: Multi-Channel
1. WhatsApp integration (Twilio)
2. Line integration
3. Channel-specific message formatting
4. Retry logic for failed deliveries

### Phase 4: Enhancements
1. News article caching and deduplication
2. Customizable digest templates
3. Customer preferences (frequency override, topic filters)
4. Analytics dashboard (open rates, engagement)
5. Export delivery reports

## Environment Variables (`.env`)

```
# News API
NEWS_API_KEY=your_newsapi_key

# Claude API
ANTHROPIC_API_KEY=your_claude_api_key

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Twilio WhatsApp
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# Line Messaging API
LINE_CHANNEL_ACCESS_TOKEN=your_line_token
LINE_CHANNEL_SECRET=your_line_secret
```

## Error Handling & Edge Cases

### News Fetching
- API rate limits: Cache results, implement exponential backoff
- No results found: Log and notify user
- Invalid query structure: Validate before saving

### Summarization
- API failures: Retry with exponential backoff, fallback to original content
- Token limits: Chunk long articles, summarize in batches

### Message Delivery
- Invalid contact info: Validate format before sending
- Delivery failures: Log error, retry up to 3 times, mark as failed
- Channel unavailable: Fallback to email if configured

### Automation
- Overlapping schedules: Prevent duplicate sends within 1-hour window
- Long-running tasks: Implement timeout (5 minutes max per rule)
- Database locks: Use connection pooling, handle conflicts gracefully

## Dependencies (`requirements.txt`)

```
Flask==3.0.0
APScheduler==3.10.4
requests==2.31.0
anthropic==0.18.1
twilio==9.0.0
python-dotenv==1.0.0
```

## Next Steps

1. Create database schema file
2. Build database CRUD tools
3. Set up Flask application skeleton
4. Design UI screens with Pencil MCP
5. Implement Phase 1 features
6. Test with sample data
7. Deploy scheduler for automation

## Notes

- WeChat API excluded from MVP due to restricted international access
- Single-user app (no authentication) per requirements
- All temporary files go to `.tmp/` directory
- Use `py` command for all Python execution
- Follow minimal black & white UI design
