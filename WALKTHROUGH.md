# Finance Dashboard Backend - Complete Walkthrough

This guide walks you through the entire Finance Dashboard Backend system step-by-step.

---

## 📌 Table of Contents

1. [Getting Started (5 minutes)](#getting-started)
2. [Understanding the Project Structure (10 minutes)](#project-structure)
3. [Running Your First Example (10 minutes)](#first-example)
4. [Complete User Journey (15 minutes)](#user-journey)
5. [Understanding the Code](#code-walkthrough)
6. [Common Scenarios](#scenarios)

---

## Getting Started

### Step 1: Navigate to Project

```bash
cd c:\Users\gkris\OneDrive\Desktop\Zorvyn
```

### Step 2: Activate Virtual Environment

```bash
.\venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies (first time only)

```bash
pip install -r requirements.txt
```

### Step 4: Start the Server

```bash
python app.py
```

**Expected Output:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

✅ **Your backend is running!**

### Step 5: Test It Works

Open a new PowerShell terminal (keep Flask running in the first one):

```bash
.\venv\Scripts\activate
python -c "import urllib.request, json; print(json.loads(urllib.request.urlopen('http://localhost:5000/').read().decode()))"
```

**Expected:** You should see JSON output showing available endpoints.

---

## Project Structure

### File Organization

```
Zorvyn/
│
├── app.py                     ← Main Flask app (Entry point)
├── config.py                  ← Configuration (Database, JWT secrets)
├── models.py                  ← Database models (User, Record)
├── schemas.py                 ← Data validation (Marshmallow)
├── requirements.txt           ← Python dependencies
├── README.md                  ← Full API documentation
├── WALKTHROUGH.md            ← THIS FILE
│
├── instance/
│   └── finance.db            ← SQLite database (auto-created)
│
├── middleware/
│   └── role_middleware.py    ← Access control logic
│
├── routes/
│   ├── user_routes.py        ← User management endpoints
│   ├── record_routes.py      ← Financial records endpoints
│   └── dashboard_routes.py   ← Analytics & summary endpoints
│
└── venv/                      ← Virtual environment (don't edit)
```

### What Each File Does

| File | Purpose | Key Components |
|------|---------|-----------------|
| `app.py` | Flask initialization | Route registration, Swagger setup, database creation |
| `config.py` | Settings | Database URI, JWT secret, debug mode |
| `models.py` | Database schema | `User` model, `Record` model |
| `schemas.py` | Validation layer | Marshmallow schemas for JSON serialization |
| `middleware/role_middleware.py` | Access control | `@role_required` decorator for RBAC |
| `routes/user_routes.py` | User APIs | Create, read, update, delete users + login |
| `routes/record_routes.py` | Record APIs | Financial record CRUD + advanced filtering |
| `routes/dashboard_routes.py` | Analytics APIs | Summary, trends, category breakdown, recent |

---

## First Example

Let's create your first user and see it in action.

### Scenario: Create an Admin User

**Step 1:** In a new terminal, make your first user (no auth needed):

```bash
.\venv\Scripts\activate

curl -X POST http://localhost:5000/users ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"John Admin\",\"email\":\"john@example.com\",\"password\":\"mypassword123\",\"role\":\"ADMIN\"}"
```

**What happens:**
1. Flask receives the POST request at `/users`
2. Route handler in `routes/user_routes.py` processes it
3. Input is validated (name, email, password, role must be present)
4. Password is hashed using Werkzeug's `generate_password_hash()`
5. New `User` object is created and saved to SQLite database
6. Response returns the user data (without password)

**Expected Response (201 Created):**
```json
{
  "id": 1,
  "name": "John Admin",
  "email": "john@example.com",
  "role": "ADMIN"
}
```

✅ **Your first user is created!**

### Step 2: Login to Get Token

Now login with this user to get a JWT token:

```bash
curl -X POST http://localhost:5000/login ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"john@example.com\",\"password\":\"mypassword123\"}"
```

**What happens:**
1. Route handler in `routes/user_routes.py` processes login
2. User is looked up by email
3. Password is verified using `check_password_hash()`
4. JWT token is generated with user's id and role
5. Token is returned

**Expected Response (200 OK):**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc3NTA0ODA1NiwianRpIjoiOTE4ZjE4YjQtMWM1YS00MTMzLTg4N2MtYmVjNWU2YjU4N2UyIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6eyJpZCI6MSwicm9sZSI6IkFETUlOIn0sIm5iZiI6MTc3NTA0ODA1NiwiY3NyZiI6IjdjNmIyYTcxLWMzNzMtNDViOS04MWFhLWM2MGU5ODcxODU3OSIsImV4cCI6MTc3NTA0ODk1Nn0.mUrrdKMTc46W13fBb5UcBToInkvIS8ISyw14d1uJ1q4"
}
```

**Save this token** — you'll use it for protected endpoints.

---

## User Journey

### Complete Workflow: Admin Creates Records & Views Analytics

#### Phase 1: Setup

**1. Create Admin** (from previous example - already done)

**2. Create Analyst User** (as Admin)

```bash
# Save token from previous step
$token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

curl -X POST http://localhost:5000/users ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Sarah Analyst\",\"email\":\"sarah@example.com\",\"password\":\"pass456\",\"role\":\"ANALYST\"}"
```

**What happens:**
1. Request reaches `routes/user_routes.py`
2. `@role_required(['ADMIN'])` decorator in `middleware/role_middleware.py` checks:
   - Is token present? YES
   - Is user role in ['ADMIN']? YES
   - ✅ Proceed
3. New analyst user is created

**Expected Response:**
```json
{
  "id": 2,
  "name": "Sarah Analyst",
  "email": "sarah@example.com",
  "role": "ANALYST"
}
```

**3. Create Viewer User** (as Admin)

```bash
curl -X POST http://localhost:5000/users ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Mike Viewer\",\"email\":\"mike@example.com\",\"password\":\"pass789\",\"role\":\"VIEWER\"}"
```

---

#### Phase 2: Create Financial Records (Admin Only)

**4. Create Income Record**

```bash
curl -X POST http://localhost:5000/records ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":5000,\"type\":\"INCOME\",\"category\":\"Salary\",\"date\":\"2026-04-01\",\"notes\":\"Monthly salary\"}"
```

**What happens:**
1. Request hits `routes/record_routes.py` POST `/records`
2. `@role_required(['ADMIN'])` checks — user is ADMIN ✅
3. Input validated:
   - amount: 5000 ✓
   - type: "INCOME" (must be INCOME or EXPENSE) ✓
   - category: "Salary" ✓
   - date: "2026-04-01" ✓
4. New Record object created and saved to database

**Expected Response:**
```json
{
  "id": 1,
  "amount": 5000,
  "type": "INCOME",
  "category": "Salary",
  "date": "2026-04-01",
  "notes": "Monthly salary",
  "created_at": "2026-04-03T14:30:00"
}
```

**5. Create Expense Records**

```bash
# Groceries
curl -X POST http://localhost:5000/records ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":200,\"type\":\"EXPENSE\",\"category\":\"Food\",\"date\":\"2026-04-01\",\"notes\":\"Weekly groceries\"}"

# Rent
curl -X POST http://localhost:5000/records ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":1000,\"type\":\"EXPENSE\",\"category\":\"Housing\",\"date\":\"2026-04-01\",\"notes\":\"Monthly rent\"}"

# Transportation
curl -X POST http://localhost:5000/records ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":150,\"type\":\"EXPENSE\",\"category\":\"Transport\",\"date\":\"2026-04-02\",\"notes\":\"Gas and maintenance\"}"
```

---

#### Phase 3: View & Filter Records (Any Role)

**6. View All Records (as any user)**

```bash
# Get as viewer (different token)
$viewer_token = "..."  # Get via login as Mike

curl -X GET http://localhost:5000/records ^
  -H "Authorization: Bearer $viewer_token"
```

**What happens:**
1. GET `/records` with no filters
2. `@role_required(['VIEWER', 'ANALYST', 'ADMIN'])` checks — all roles allowed ✅
3. Database query returns all records
4. Pagination applied (default: page 1, 20 per page)
5. Results serialized to JSON

**Expected Response:**
```json
{
  "records": [
    {"id": 1, "amount": 5000, "type": "INCOME", "category": "Salary", ...},
    {"id": 2, "amount": 200, "type": "EXPENSE", "category": "Food", ...},
    ...
  ],
  "page": 1,
  "per_page": 20,
  "total": 4,
  "pages": 1
}
```

**7. Filter Records by Type**

```bash
# Get only EXPENSE records
curl -X GET "http://localhost:5000/records?type=EXPENSE" ^
  -H "Authorization: Bearer $token"
```

**What happens:**
1. Query parameter `type=EXPENSE` is extracted in `routes/record_routes.py`
2. SQLAlchemy filter is applied: `query.filter_by(type="EXPENSE")`
3. Returns only expense records

**8. Filter by Category & Date Range**

```bash
# Get food expenses in April
curl -X GET "http://localhost:5000/records?type=EXPENSE&category=Food&start_date=2026-04-01&end_date=2026-04-30" ^
  -H "Authorization: Bearer $token"
```

**What happens:**
1. Multiple filters combined:
   - `type="EXPENSE"`
   - `category.ilike('%Food%')` (partial match)
   - `date >= 2026-04-01 AND date <= 2026-04-30`
2. SQL query with WHERE clause executes
3. Only matching records returned

**9. Search Records**

```bash
# Search for records mentioning "salary"
curl -X GET "http://localhost:5000/records?q=salary" ^
  -H "Authorization: Bearer $token"
```

**What happens:**
1. `q=salary` triggers full-text search
2. Searches both `notes` and `category` fields (case-insensitive)
3. Returns matching records

**10. Pagination**

```bash
# Get page 2 with 5 items per page
curl -X GET "http://localhost:5000/records?page=2&per_page=5" ^
  -H "Authorization: Bearer $token"
```

---

#### Phase 4: View Dashboard Analytics (Role-Based)

**11. Get Financial Summary** (VIEWER+ allowed)

```bash
curl -X GET http://localhost:5000/summary ^
  -H "Authorization: Bearer $viewer_token"
```

**What happens:**
1. Dashboard route in `routes/dashboard_routes.py`
2. `@role_required(['VIEWER', 'ANALYST', 'ADMIN'])` allows viewers ✅
3. SQL aggregation queries execute:
   - `func.sum(Record.amount).filter_by(type="INCOME")` → calculates total income
   - Same for expenses
   - Net balance = income - expense
4. Results returned

**Expected Response:**
```json
{
  "total_income": 5000,
  "total_expense": 1350,
  "net_balance": 3650
}
```

**12. Get Monthly Trends** (ANALYST+ only)

```bash
curl -X GET http://localhost:5000/summary/monthly ^
  -H "Authorization: Bearer $analyst_token"
```

**What happens:**
1. `@role_required(['ANALYST', 'ADMIN'])` checks — analyst allowed ✅
2. If VIEWER tries this, gets **403 Forbidden**:

```bash
curl -X GET http://localhost:5000/summary/monthly ^
  -H "Authorization: Bearer $viewer_token"

# Response: {"message": "Access denied"} - 403
```

3. For authorized users, last 6 months calculated:
   - Loop through past 6 months
   - For each month, calculate income, expense, net
   - SQL queries with date range filters

**Expected Response:**
```json
[
  {
    "month": "2026-04",
    "income": 5000,
    "expense": 1350,
    "net": 3650
  },
  {
    "month": "2026-03",
    "income": 0,
    "expense": 0,
    "net": 0
  }
]
```

**13. Get Category Breakdown** (ANALYST+ only)

```bash
curl -X GET http://localhost:5000/summary/category ^
  -H "Authorization: Bearer $analyst_token"
```

**What happens:**
1. SQL GROUP BY query:
   - Group records by category for each type
   - Sum amounts within each group
2. Results reorganized as dict

**Expected Response:**
```json
{
  "income": {
    "Salary": 5000
  },
  "expense": {
    "Food": 200,
    "Housing": 1000,
    "Transport": 150
  }
}
```

---

#### Phase 5: Update & Delete Records (Admin Only)

**14. Update a Record**

```bash
curl -X PUT http://localhost:5000/records/1 ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":5500,\"notes\":\"Updated salary note\"}"
```

**What happens:**
1. Record with ID 1 is fetched from database
2. Fields are updated (amount: 5000 → 5500)
3. Other fields unchanged if not in request
4. Updated record saved

**15. Delete a Record**

```bash
curl -X DELETE http://localhost:5000/records/1 ^
  -H "Authorization: Bearer $token"
```

**What happens:**
1. Record loaded from database
2. Deleted permanently
3. Response: `{"message": "Record deleted"}` - 200

---

## Code Walkthrough

### Understanding the Flow: Create Record

When you `POST /records`, here's what happens:

#### 1. Request Arrives at Flask

```python
# in routes/record_routes.py
@record_bp.route('/records', methods=['POST'])
@role_required(['ADMIN'])  # ← CHECK ROLE FIRST
def create_record():
    data = request.json  # Get JSON body
```

#### 2. Middleware Checks Auth

```python
# in middleware/role_middleware.py
def role_required(allowed_roles):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()  # Is token valid?
                user = get_jwt_identity()  # Who is this?
                if user['role'] not in allowed_roles:  # Can they do this?
                    return jsonify({"message": "Access denied"}), 403
                return fn(*args, **kwargs)  # Yes, call the route handler
            except Exception:
                return jsonify({"message": "Authentication required"}), 401
        return decorator
    return wrapper
```

#### 3. Handler Validates Input

```python
# in routes/record_routes.py
def create_record():
    data = request.json
    
    # Check required fields
    if not data or not all(k in data for k in ['amount', 'type', 'category']):
        return jsonify({"message": "Missing required fields"}), 400
    
    # Validate type
    if data['type'] not in ['INCOME', 'EXPENSE']:
        return jsonify({"message": "Type must be INCOME or EXPENSE"}), 400
```

#### 4. Handler Creates & Saves Model

```python
    # Create Record object (from models.py)
    record = Record(
        amount=data['amount'],
        type=data['type'],
        category=data['category'],
        date=datetime.strptime(data.get('date', datetime.now().date().isoformat()), '%Y-%m-%d').date(),
        notes=data.get('notes', '')
    )
    
    # Save to database
    db.session.add(record)
    db.session.commit()
```

#### 5. Handler Serializes & Returns

```python
    # Use Marshmallow schema to convert model to JSON
    return jsonify(record_schema.dump(record)), 201
```

**Result**: User gets 201 Created with JSON data.

---

### Understanding Role Check: Summary Endpoint

Look at how different roles are handled:

```python
# routes/dashboard_routes.py

# VIEWER can see summary
@dashboard_bp.route('/summary', methods=['GET'])
@role_required(['VIEWER', 'ANALYST', 'ADMIN'])  # ← All 3 roles
def summary():
    # Calculate totals
    return jsonify({...})

# But only ANALYST can see monthly trends
@dashboard_bp.route('/summary/monthly', methods=['GET'])
@role_required(['ANALYST', 'ADMIN'])  # ← Only 2 roles
def monthly_trends():
    # Calculate monthly data
    return jsonify([...])
```

**Same logic, different allowed roles.**

---

## Scenarios

### Scenario 1: Viewer Tries to Create Record

```bash
# VIEWER token (not ADMIN)
curl -X POST http://localhost:5000/records ^
  -H "Authorization: Bearer $viewer_token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":100,\"type\":\"EXPENSE\",\"category\":\"Food\"}"
```

**Result**: 403 Forbidden
```json
{"message": "Access denied"}
```

**Why?** The route decorator says `@role_required(['ADMIN'])`, VIEWER isn't in that list.

---

### Scenario 2: Analyst Views All Records

```bash
curl -X GET http://localhost:5000/records ^
  -H "Authorization: Bearer $analyst_token"
```

**Result**: 200 OK - List of records
```json
{"records": [...], "page": 1, ...}
```

**Why?** The route allows `['VIEWER', 'ANALYST', 'ADMIN']`, and ANALYST is in that list.

---

### Scenario 3: Missing Auth Token

```bash
# No Authorization header
curl -X GET http://localhost:5000/records
```

**Result**: 401 Unauthorized
```json
{"message": "Authentication required"}
```

**Why?** The middleware tries to `verify_jwt_in_request()`, which fails when no token is provided.

---

### Scenario 4: Invalid Record Type

```bash
curl -X POST http://localhost:5000/records ^
  -H "Authorization: Bearer $token" ^
  -H "Content-Type: application/json" ^
  -d "{\"amount\":100,\"type\":\"INVALID\",\"category\":\"Food\"}"
```

**Result**: 400 Bad Request
```json
{"message": "Type must be INCOME or EXPENSE"}
```

**Why?** Route validation checks: `if data['type'] not in ['INCOME', 'EXPENSE']`

---

### Scenario 5: Update User Role

```bash
# Admin updates analyst to viewer
curl -X PATCH http://localhost:5000/users/2 ^
  -H "Authorization: Bearer $admin_token" ^
  -H "Content-Type: application/json" ^
  -d "{\"role\":\"VIEWER\"}"
```

**What happens:**
1. Route checks: `@role_required(['ADMIN'])` ✅
2. User with ID 2 is loaded
3. Role field updated to VIEWER
4. Changes committed to database

**Result**: 200 OK
```json
{"id": 2, "name": "Sarah Analyst", "email": "sarah@example.com", "role": "VIEWER"}
```

Now Sarah is a VIEWER (can't view monthly trends anymore).

---

## Testing with Swagger UI

Instead of curl, use the interactive API docs:

```
http://localhost:5000/apidocs
```

**Benefits:**
- Visual interface
- Try endpoints without curl
- See response schemas
- Auto-filled headers

**Steps:**
1. Navigate to http://localhost:5000/apidocs
2. Click "Authorize" button
3. Paste your JWT token
4. Try any endpoint
5. See request/response

---

## Troubleshooting

### Issue: "Address already in use"
**Cause**: Port 5000 is taken
**Solution**:
```bash
# Kill existing Flask process
Get-Process python | Stop-Process

# Or run on different port
python app.py --port 5001
```

### Issue: "No such table: user"
**Cause**: Database not created
**Solution**: 
```bash
# Delete database and restart
Remove-Item instance/finance.db
python app.py  # Will recreate
```

### Issue: "Invalid token"
**Cause**: Old or malformed token
**Solution**: Login again to get new token

### Issue: "FOREIGN KEY constraint failed"
**Cause**: Referenced record doesn't exist
**Solution**: Check that IDs exist in database

---

## Next Steps

Now that you understand the system:

1. **Explore the code**: Open each file and read comments
2. **Test more endpoints**: Use Swagger UI or curl
3. **Modify & extend**: Add new features (e.g., budgets, recurring transactions)
4. **Build a frontend**: Connect a React/Vue app to your API
5. **Deploy**: Put on a server (Heroku, AWS, Azure, etc.)

---

## Quick Reference: Common Commands

```bash
# Activate environment
.\venv\Scripts\activate

# Start server
python app.py

# Create user
curl -X POST http://localhost:5000/users -H "Content-Type: application/json" -d "{...}"

# Login
curl -X POST http://localhost:5000/login -H "Content-Type: application/json" -d "{...}"

# View records with auth
curl -X GET http://localhost:5000/records -H "Authorization: Bearer YOUR_TOKEN"

# View Swagger docs
http://localhost:5000/apidocs

# View API reference
http://localhost:5000/
```

---

**Happy Coding! 🎉**

For more details, see [README.md](README.md)
