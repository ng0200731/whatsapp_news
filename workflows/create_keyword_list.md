# Create Keyword List Workflow

**Objective**: Create a new keyword list for tracking news topics

**Required Inputs**:
- List name (string)
- Search query (text or JSON structure)
- Auto-enabled flag (boolean)

**Tools Used**:
- `db_keyword_list.py` - Database operations

**Expected Outputs**:
- New keyword list created in database
- Redirect to keyword lists page

## Steps

### 1. User Navigates to Create Form
- Click "New List" button on keyword lists page
- Form displays with empty fields

### 2. Enter List Name
- User provides descriptive name
- Examples: "AI Technology", "Climate Change", "Startup Funding"
- Validation: Required, max 255 characters

### 3. Build Search Query

**Phase 1 (MVP) - Simple Text Query**:
- Single text input field
- User enters keywords
- Stored as JSON: `{"type": "simple", "text": "keyword"}`

**Phase 2 (Planned) - Visual Query Builder**:
- AND operator: All keywords must match
- OR operator: Any keyword can match
- NOT operator: Exclude keywords
- Proximity: Keywords near each other
- Example: `(AI OR "artificial intelligence") AND (startup OR company) NOT cryptocurrency`

### 4. Set Auto-Enabled Flag
- Checkbox: "Enable automatic delivery"
- If checked: List will be processed by automation rules
- If unchecked: Manual send only

### 5. Validate Input
- Name is not empty
- Query is not empty
- Query structure is valid (for complex queries)

**Edge Cases**:
- Duplicate name: Allow (no unique constraint)
- Empty query: Display error
- Invalid query syntax: Display error with suggestions

### 6. Save to Database
- Call `db_keyword_list.create_keyword_list()`
- Generate unique ID
- Set timestamps
- Commit transaction

### 7. Optional: Test Fetch
- Button: "Preview Results"
- Fetch sample articles (5-10)
- Display titles and sources
- Allow user to refine query

### 8. Redirect to List Page
- Show success message
- Display new list in table
- Highlight newly created list

## Query JSON Structure

### Simple Query (Phase 1)
```json
{
  "type": "simple",
  "text": "artificial intelligence"
}
```

### Complex Query (Phase 2)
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

## Error Handling

### Validation Errors
- Empty name: "List name is required"
- Empty query: "Search query is required"
- Invalid JSON: "Query structure is invalid"

### Database Errors
- Connection failed: Display error, allow retry
- Constraint violation: Should not occur (no unique constraints)

## Success Criteria

- Keyword list created with valid data
- List appears in keyword lists table
- User can edit or delete list
- List can be used for news fetching
