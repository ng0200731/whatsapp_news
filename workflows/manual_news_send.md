# Manual News Send Workflow

**Objective**: Manually fetch news, generate digest, and send to selected customers

**Required Inputs**:
- Keyword list ID
- List of customer IDs (recipients)

**Tools Used**:
- `fetch_news.py` - Fetch news articles
- `summarize_articles.py` - Generate digest
- `send_email.py` / `send_whatsapp.py` / `send_line.py` - Deliver messages

**Expected Outputs**:
- News articles saved to database
- Digest generated
- Messages sent to customers
- Delivery logs created

## Steps

### 1. User Selects Keyword List
- Navigate to manual send interface
- Select keyword list from dropdown
- System displays keyword list name and query

### 2. Fetch Latest News
- System calls `fetch_news.py` with keyword list ID
- Articles are fetched from NewsAPI
- Articles saved to `news_articles` table
- Display count of articles fetched

**Edge Cases**:
- No articles found: Display message, allow user to adjust date range
- API rate limit: Display error, suggest trying later
- Invalid API key: Display configuration error

### 3. Generate Digest
- System calls `summarize_articles.py` with keyword list ID
- Claude API generates summary of articles
- Display digest preview to user
- Allow user to regenerate if needed

**Edge Cases**:
- No articles to summarize: Cannot proceed
- API error: Display error, allow retry
- Token limit exceeded: Reduce number of articles

### 4. Select Recipients
- Display list of all customers
- Allow filtering by group
- Show customer name, preferred channel, contact info
- Allow multi-select

**Edge Cases**:
- No customers exist: Prompt to add customers first
- Customer missing contact info: Display warning, exclude from send

### 5. Preview and Confirm
- Show digest content
- Show list of recipients with channels
- Display send button
- Confirm action

### 6. Send Messages
- For each selected customer:
  - Get preferred channel (email/whatsapp/line)
  - Call appropriate send tool
  - Log delivery status
- Display progress indicator
- Show results summary

**Edge Cases**:
- Delivery failure: Log error, continue with other customers
- Invalid credentials: Display configuration error
- Network timeout: Retry up to 3 times

### 7. Display Results
- Show success count
- Show failure count with reasons
- Link to delivery logs
- Option to retry failed deliveries

## Error Handling

### NewsAPI Errors
- Rate limit exceeded: Wait and retry, or reduce frequency
- Invalid query: Validate query structure before sending
- Network timeout: Retry with exponential backoff

### Claude API Errors
- Rate limit: Wait and retry
- Token limit: Reduce article count or split into batches
- Invalid API key: Display configuration instructions

### Delivery Errors
- Invalid email: Validate format before sending
- SMTP authentication failed: Check credentials
- WhatsApp/Line API errors: Log and display to user

## Performance Considerations

- Fetch news: ~2-5 seconds
- Generate digest: ~5-10 seconds (depends on article count)
- Send emails: ~1-2 seconds per email
- Send WhatsApp/Line: ~1-2 seconds per message

**Total time estimate**: 10-30 seconds for typical workflow

## Success Criteria

- Articles fetched and saved
- Digest generated successfully
- Messages sent to all valid recipients
- Delivery logs created for all attempts
- User sees clear success/failure feedback
