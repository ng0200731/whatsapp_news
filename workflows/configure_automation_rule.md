# Configure Automation Rule Workflow

**Objective**: Create an automation rule to automatically send news digests on a schedule

**Required Inputs**:
- Keyword list ID
- Target (group or individual customer)
- Frequency (daily, weekly, monthly)
- Send time (HH:MM format)
- Active status (boolean)

**Tools Used**:
- `db_automation_rule.py` - Database operations
- `process_automation_rules.py` - Scheduler execution

**Expected Outputs**:
- New automation rule created
- Rule appears in automation rules list
- Scheduler will process rule at scheduled time

## Steps

### 1. Navigate to Automation Rules
- Click "Automation Rules" in sidebar (clock icon)
- View existing rules (if any)
- Click "New Rule" button

### 2. Select Keyword List
- Dropdown shows all available keyword lists
- Select the list you want to automate
- This determines what news will be fetched

**Edge Cases**:
- No keyword lists exist: Prompt to create one first
- Keyword list has no query: Will fail during execution

### 3. Choose Target
- Select target type: "Customer Group" or "Individual Customer"
- If Group: Select from VIP, potential, fresh, present
- If Customer: Select specific customer from list

**Target Type Considerations**:
- **Group**: Sends to all customers in that group
  - Advantage: Easy to manage, scales automatically
  - Use case: Send to all VIP customers
- **Customer**: Sends to one specific person
  - Advantage: Personalized delivery
  - Use case: CEO gets daily digest

**Edge Cases**:
- Group has no members: Rule will execute but send nothing
- Customer has invalid contact info: Delivery will fail and log error

### 4. Set Frequency
- **Daily**: Runs every day at specified time
- **Weekly**: Runs once per week (every 7 days)
- **Monthly**: Runs once per month (every 30 days)

**Frequency Logic**:
- System checks `last_sent_at` timestamp
- Daily: Sends if last sent was before today
- Weekly: Sends if last sent was 7+ days ago
- Monthly: Sends if last sent was 30+ days ago

### 5. Set Send Time
- 24-hour format (HH:MM)
- Examples: 09:00 (9 AM), 14:30 (2:30 PM), 18:00 (6 PM)
- Time is checked every 5 minutes by scheduler

**Time Considerations**:
- Scheduler checks every 5 minutes
- Rule executes if current time >= send_time
- If you set 09:00, it may execute between 09:00-09:05
- Set time based on when customers are most likely to read

### 6. Set Active Status
- Checked: Rule will run automatically
- Unchecked: Rule is paused (won't execute)
- Can toggle later without editing rule

### 7. Save Rule
- Click "Create Rule"
- System validates all inputs
- Rule saved to database
- Redirects to rules list

**Validation**:
- All fields required
- Send time must be valid HH:MM format
- Target ID must exist (group or customer)

### 8. Verify Rule
- Rule appears in automation rules table
- Shows: keyword list, target, frequency, time, status
- Status shows "Active" (green) or "Inactive" (gray)
- Last sent shows "Never" until first execution

## How Automation Executes

### Scheduler Process

1. **Scheduler runs** (every 5 minutes)
   ```bash
   py tools\process_automation_rules.py
   ```

2. **Check for due rules**
   - Query all active rules
   - Filter by send_time <= current_time
   - Filter by last_sent_at based on frequency

3. **For each due rule:**
   - Fetch news for keyword list (last 24 hours)
   - Generate AI digest
   - Resolve target customers (expand groups)
   - Send to each customer via preferred channel
   - Log all delivery attempts
   - Update last_sent_at timestamp

4. **Continue checking** every 5 minutes

### Execution Example

**Rule Configuration:**
- Keyword list: "AI Technology"
- Target: VIP group (3 customers)
- Frequency: Daily
- Send time: 09:00
- Active: Yes

**Execution Timeline:**
- 09:00 AM: Scheduler checks, rule is due
- 09:01 AM: Fetches 5 new AI articles
- 09:02 AM: Generates digest with Claude
- 09:03 AM: Sends to customer 1 (email) ✓
- 09:03 AM: Sends to customer 2 (whatsapp) ✓
- 09:04 AM: Sends to customer 3 (email) ✗ (invalid email)
- 09:04 AM: Updates last_sent_at to 2026-03-17 09:04:00
- 09:04 AM: Logs 2 successes, 1 failure

**Next Day:**
- 09:00 AM: Scheduler checks again
- Rule is due (last sent was yesterday)
- Process repeats

## Managing Rules

### Pause a Rule
- Click "Pause" button in rules table
- Rule status changes to "Inactive"
- Scheduler will skip this rule
- Can reactivate anytime

### Edit a Rule
- Click "Edit" link
- Modify any field
- Save changes
- Takes effect on next scheduler run

### Delete a Rule
- Click "Delete" button
- Confirm deletion
- Rule removed from database
- Cannot be recovered

## Error Handling

### News Fetching Errors
- API rate limit: Logged, rule skipped for this run
- No articles found: Logged, no digest sent
- Invalid query: Logged, rule should be fixed

### Digest Generation Errors
- Claude API error: Logged, retried once
- Token limit: Reduce article count automatically
- No articles to summarize: Skip sending

### Delivery Errors
- Invalid email: Logged, continue with other customers
- SMTP auth failed: Logged, all emails fail
- WhatsApp/Line API error: Logged, specific customer fails

### Scheduler Errors
- Database connection lost: Retry next cycle
- Tool import error: Scheduler stops, needs fix
- Unhandled exception: Logged, continue with next rule

## Monitoring

### Check Execution
- View "Delivery Logs" page
- Filter by date/customer/keyword list
- See success/failure status
- Read error messages

### Check Rule Status
- View "Automation Rules" page
- See last_sent_at timestamp
- Verify active status
- Check target configuration

### Scheduler Output
When running scheduler manually:
```
==============================================================
Scheduler run: 2026-03-17 09:00:15
==============================================================
Found 2 rules due for execution

[2026-03-17 09:00:15] Processing rule 1
  Keyword list: AI Technology
  Fetching news...
  Fetched 5 articles, saved 3 new
  Generating digest...
  Digest generated (3 articles)
  Sending to 3 customers...
    → John Doe (email)
      ✓ Sent
    → Jane Smith (whatsapp)
      ✓ Sent
    → Bob Wilson (email)
      ✗ Failed: Invalid email address

==============================================================
Summary: 2 rules succeeded, 0 failed
==============================================================
```

## Best Practices

### Rule Design
- Start with one rule per keyword list
- Test with individual customer first
- Then expand to groups
- Use descriptive names for keyword lists

### Timing
- Avoid peak hours (too many rules at once)
- Stagger send times (9:00, 9:30, 10:00)
- Consider customer timezone
- Morning digests work best (8-10 AM)

### Frequency
- Daily: For time-sensitive topics (breaking news)
- Weekly: For general interest (industry updates)
- Monthly: For summaries (monthly roundup)

### Monitoring
- Check logs daily for first week
- Fix any recurring errors
- Adjust frequency based on feedback
- Pause rules that consistently fail

## Success Criteria

- Rule created with valid configuration
- Scheduler processes rule at correct time
- News fetched and digest generated
- Messages delivered to target customers
- Delivery logs show success/failure
- last_sent_at updated after execution
- Rule continues to run on schedule
