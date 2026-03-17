# News Messenger Web Application

A web application for managing news keyword lists, customers, and automated news delivery via multiple channels (email, WhatsApp, Line).

## Features

- **Keyword Lists**: Create and manage news search queries with fuzzy search support
- **Customer Management**: Add customers with multiple contact methods (email, WhatsApp, Line)
- **Customer Groups**: Organize customers into VIP, potential, fresh, and present groups
- **Automation Rules**: Configure automatic news delivery by schedule (daily, weekly, monthly)
- **Multi-Channel Delivery**: Send news summaries via email, WhatsApp, or Line

## Setup

### 1. Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 2. Initialize Database

```bash
py tools\db_init.py
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your API keys:

```bash
copy .env.example .env
```

Required API keys:
- NewsAPI key (get from https://newsapi.org/)
- Anthropic API key for Claude (get from https://console.anthropic.com/)
- Email SMTP credentials
- Twilio credentials for WhatsApp
- Line Messaging API credentials

### 4. Run the Application

```bash
py app.py
```

The application will be available at http://localhost:5000

## Project Structure

```
whatapp_send/
├── .tmp/                  # Temporary files and database
├── sql/                   # Database schema
├── tools/                 # Python scripts for data operations
├── workflows/             # Workflow documentation (SOPs)
├── templates/             # HTML templates
├── static/               # CSS and static assets
├── app.py                # Flask application
└── requirements.txt      # Python dependencies
```

## Usage

### Creating a Keyword List

1. Navigate to "Keyword Lists" in the sidebar
2. Click "New List"
3. Enter a name and search query
4. Toggle "Enable automatic delivery" if desired
5. Click "Create List"

### Adding Customers

1. Navigate to "Customers" in the sidebar
2. Click "New Customer"
3. Fill in customer details and contact information
4. Select preferred communication channel
5. Assign to customer groups
6. Click "Create Customer"

### Viewing Groups

Navigate to "Groups" to see all customer groups and their member counts. Customers are assigned to groups when creating or editing them.

## Development Status

**Phase 1 (MVP) - Completed:**
- ✓ Database schema and CRUD operations
- ✓ Flask application with routes
- ✓ Keyword list management (simple text search)
- ✓ Customer management
- ✓ Customer groups
- ✓ Minimal black & white UI design

**Phase 2 (Core Functionality) - Completed:**
- ✓ News fetching from NewsAPI
- ✓ AI summarization with Claude
- ✓ Email delivery via SMTP
- ✓ WhatsApp delivery via Twilio
- ✓ Line delivery via Line Messaging API
- ✓ Manual send interface
- ✓ Delivery logging and monitoring
- ✓ Workflow documentation

**Phase 3 - Planned:**
- Visual query builder for complex searches (AND/OR/NOT operators)
- Automation rules configuration
- Scheduled delivery system (APScheduler integration)
- Customer preferences and filters
- Analytics dashboard

## Design Philosophy

This application follows the **WAT framework** (Workflows, Agents, Tools):
- **Workflows**: Markdown SOPs defining processes
- **Agents**: AI orchestration and decision-making
- **Tools**: Deterministic Python scripts for execution

The UI follows a minimal black & white aesthetic inspired by Japanese-Swiss design principles.

## License

Proprietary
