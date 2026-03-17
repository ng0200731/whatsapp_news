-- News Messenger Application Database Schema
-- Created: 2026-03-17

-- Keyword lists with complex query support
CREATE TABLE keyword_lists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    query_json TEXT NOT NULL,  -- JSON structure for complex queries
    auto_enabled INTEGER DEFAULT 0,  -- 0=manual, 1=auto
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Customer contact information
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

-- Customer groups (VIP, potential, fresh, present)
CREATE TABLE customer_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Many-to-many relationship between customers and groups
CREATE TABLE customer_group_memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (group_id) REFERENCES customer_groups(id) ON DELETE CASCADE,
    UNIQUE(customer_id, group_id)
);

-- Automation rules linking keyword lists to customers/groups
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

-- Cached news articles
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

-- Delivery logs for tracking sent messages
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

-- Insert default customer groups
INSERT INTO customer_groups (name, description) VALUES
    ('VIP', 'VIP customers with highest priority'),
    ('potential', 'Potential customers for conversion'),
    ('fresh', 'New customers recently acquired'),
    ('present', 'Current active customers');
