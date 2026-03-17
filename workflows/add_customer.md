# Add Customer Workflow

**Objective**: Add a new customer with contact information and group assignments

**Required Inputs**:
- Customer name (string)
- Contact information (email, WhatsApp, Line ID)
- Preferred channel (email/whatsapp/line)
- Group assignments (list of group IDs)

**Tools Used**:
- `db_customer.py` - Customer database operations
- `db_group.py` - Group membership operations

**Expected Outputs**:
- New customer created in database
- Group memberships established
- Redirect to customers page

## Steps

### 1. User Navigates to Create Form
- Click "New Customer" button on customers page
- Form displays with empty fields
- Groups displayed as checkboxes

### 2. Enter Customer Name
- User provides full name
- Examples: "John Smith", "Acme Corp", "Jane Doe"
- Validation: Required, max 255 characters

### 3. Enter Contact Information
- Email address (optional)
- WhatsApp number (optional, format: +1234567890)
- Line ID (optional)
- At least one contact method required

**Validation**:
- Email: Valid email format
- WhatsApp: Valid phone number with country code
- Line ID: Any string

### 4. Select Preferred Channel
- Dropdown: email / whatsapp / line
- Must match one of the provided contact methods
- Default: email (if provided)

**Edge Cases**:
- Preferred channel selected but no contact info: Display error
- Multiple contact methods but no preference: Require selection

### 5. Assign to Groups
- Checkboxes for each group:
  - VIP
  - potential
  - fresh
  - present
- Multiple selections allowed
- None selected is valid

### 6. Validate Input
- Name is not empty
- At least one contact method provided
- Preferred channel has corresponding contact info
- Email format is valid (if provided)
- Phone number format is valid (if provided)

**Edge Cases**:
- All fields empty: Display multiple errors
- Invalid email: "Please enter a valid email address"
- Invalid phone: "Phone number must include country code (+1234567890)"

### 7. Save to Database
- Call `db_customer.create_customer()`
- Generate unique ID
- Set timestamps
- Get new customer ID

### 8. Set Group Memberships
- Call `db_group.set_customer_groups(customer_id, group_ids)`
- Create entries in `customer_group_memberships` table
- Handle duplicates gracefully

### 9. Redirect to Customers Page
- Show success message
- Display new customer in table
- Show assigned groups

## Contact Information Formats

### Email
- Format: `user@domain.com`
- Validation: Standard email regex
- Example: `john.smith@example.com`

### WhatsApp
- Format: `+[country code][number]`
- Example: `+12025551234`
- Note: Must be registered with WhatsApp

### Line ID
- Format: Any string
- Example: `john_smith_123`
- Note: User must have Line app installed

## Error Handling

### Validation Errors
- Empty name: "Customer name is required"
- No contact info: "At least one contact method is required"
- Preferred channel mismatch: "Selected channel requires contact information"
- Invalid email: "Please enter a valid email address"
- Invalid phone: "Phone number must start with + and country code"

### Database Errors
- Connection failed: Display error, allow retry
- Duplicate email: Allow (no unique constraint)

## Success Criteria

- Customer created with valid data
- Contact information stored correctly
- Group memberships established
- Customer appears in customers table
- User can edit or delete customer
- Customer can receive messages via preferred channel
