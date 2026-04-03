# Finance Dashboard Backend System

A comprehensive backend system for managing financial records with role-based access control, real-time analytics, and aggregated insights.

## 🎯 Overview

This backend application demonstrates core principles of backend engineering:
- **Clean Architecture**: Separation of concerns via blueprints, middleware, models, and schemas
- **Role-Based Access Control (RBAC)**: Three-tier permission model with JWT authentication
- **Data Validation**: Input validation at route level with meaningful error responses
- **Business Logic**: Aggregated analytics and dashboard insights via SQL queries
- **API Design**: RESTful endpoints with proper HTTP semantics and status codes

---

## 📋 Core Features

### 1. **User & Role Management**
- **Roles**: VIEWER (read-only), ANALYST (read + analytics), ADMIN (full CRUD + user mgmt)
- **User Operations**: Create, read, update, delete users
- **Authentication**: JWT-based with secure password hashing (scrypt)
- **Status Tracking**: Active/inactive user statuses

### 2. **Financial Records**
- **CRUD Operations**: Create, read, update, delete records
- **Record Schema**: 
  - `amount` (numeric)
  - `type` (INCOME or EXPENSE)
  - `category` (string)
  - `date` (date)
  - `notes` (description)
  - `created_at` (timestamp)
- **Advanced Filtering**:
  - Filter by type, category, date range
  - Full-text search across notes and categories
  - Pagination (page, per_page)
  - Sorting by date (newest first)

### 3. **Dashboard Analytics**
- **Summary Endpoints**:
  - Total income and expense calculations
  - Net balance computation
  - Category-wise breakdown
  - Monthly trend analysis (last 6 months)
  - Recent transactions (latest entries)

### 4. **Access Control**
- **Middleware-based**: `@role_required` decorator enforces RBAC
- **Token Verification**: Every protected endpoint validates JWT
- **Clear Enforcement**:
  - VIEWER can only read data
  - ANALYST can read + view analytics
  - ADMIN has full access

### 5. **Error Handling & Validation**
- **HTTP Status Codes**:
  - `201` Created, `200` OK
  - `400` Bad Request (validation errors)
  - `401` Unauthorized (missing auth)
  - `403` Forbidden (insufficient role)
  - `404` Not Found
  - `409` Conflict (duplicate email)
  - `500` Server Error
- **Input Validation**: Email uniqueness, required fields, type checking
- **Meaningful Messages**: Every error includes a descriptive message

### 6. **Data Persistence**
- **SQLite Database**: `instance/finance.db`
- **SQLAlchemy ORM**: Type-safe, migration-friendly
- **Schema Definition**: Models in `models.py` with clear fields and constraints

---

## 🏗️ Project Structure

```
Zorvyn/
├── README.md                  # This file
├── app.py                     # Flask app initialization, routes setup, Swagger config
├── config.py                  # Configuration (DB URI, JWT secret, etc.)
├── models.py                  # SQLAlchemy models: User, Record
├── schemas.py                 # Marshmallow schemas for serialization/validation
├── requirements.txt           # Python dependencies
│
├── middleware/
│   └── role_middleware.py     # @role_required decorator for RBAC enforcement
│
├── routes/
│   ├── user_routes.py         # User CRUD + login endpoint
│   ├── record_routes.py        # Record CRUD + advanced filtering/pagination
│   └── dashboard_routes.py    # Analytics & aggregation endpoints
│
├── instance/
│   └── finance.db             # SQLite database (auto-created)
│
└── venv/                       # Python virtual environment
```

### Architectural Decisions

1. **Blueprint-based Routes**: Each entity (users, records, dashboard) has its own blueprint for modularity
2. **Middleware for RBAC**: Custom decorator pattern for clean, reusable access control
3. **Marshmallow Schemas**: Handles validation and serialization, reduces boilerplate
4. **Composition over Inheritance**: Middleware composes with route handlers rather than deep OOP hierarchies
5. **Explicit over Implicit**: Error messages, role checks, and business logic are clear and verbose

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone/navigate to project
cd c:\Users\gkris\OneDrive\Desktop\Zorvyn

# Create virtual environment (if not exists)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
.\venv\Scripts\activate
python app.py

# Server starts at http://localhost:5000
```

### First Time Setup

The first user created will become an ADMIN automatically (no auth required). Subsequent users require ADMIN authentication.

```bash
# Create first admin user
curl -X POST http://localhost:5000/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Admin User",
    "email": "admin@example.com",
    "password": "secure_password",
    "role": "ADMIN"
  }'
```

---

## 📚 API Documentation

### Root Endpoints

#### `GET /`
- **Purpose**: API overview
- **Response**: Lists all available endpoints with descriptions
- **Auth**: None

#### `GET /docs`
- **Purpose**: Quick reference for record filtering parameters
- **Response**: Query parameter guide for `/records` endpoint
- **Auth**: None

#### `GET /apidocs`
- **Purpose**: Interactive Swagger UI
- **Response**: Auto-generated API documentation with all endpoints
- **Auth**: None

---

### User Management

#### `POST /users`
Create a new user (ADMIN only, except first user).

```bash
curl -X POST http://localhost:5000/users \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Analyst",
    "email": "analyst@example.com",
    "password": "password123",
    "role": "ANALYST"
  }'
```

**Response (201 Created)**:
```json
{
  "id": 2,
  "name": "John Analyst",
  "email": "analyst@example.com",
  "role": "ANALYST"
}
```

#### `GET /users`
List all users (ANALYST+ only).

```bash
curl -X GET http://localhost:5000/users \
  -H "Authorization: Bearer <token>"
```

**Response (200 OK)**:
```json
[
  {"id": 1, "name": "Admin User", "email": "admin@example.com", "role": "ADMIN"},
  {"id": 2, "name": "John Analyst", "email": "analyst@example.com", "role": "ANALYST"}
]
```

#### `PATCH /users/<id>`
Update user role or status (ADMIN only).

```bash
curl -X PATCH http://localhost:5000/users/2 \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"role": "VIEWER", "status": "INACTIVE"}'
```

**Response (200 OK)**:
```json
{"id": 2, "name": "John Analyst", "email": "analyst@example.com", "role": "VIEWER"}
```

#### `DELETE /users/<id>`
Delete a user (ADMIN only).

```bash
curl -X DELETE http://localhost:5000/users/2 \
  -H "Authorization: Bearer <token>"
```

#### `POST /login`
Authenticate and receive JWT token.

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "secure_password"}'
```

**Response (200 OK)**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

### Financial Records

#### `POST /records`
Create a financial record (ADMIN only).

```bash
curl -X POST http://localhost:5000/records \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000,
    "type": "INCOME",
    "category": "Salary",
    "date": "2026-04-01",
    "notes": "Monthly salary"
  }'
```

#### `GET /records`
Retrieve records with filtering, searching, and pagination (VIEWER+).

**Query Parameters**:
- `type`: INCOME or EXPENSE
- `category`: Partial match search
- `q`: Full-text search (notes + category)
- `start_date`: YYYY-MM-DD format
- `end_date`: YYYY-MM-DD format
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 20, max: 100)

```bash
# Get expenses in "Food" category from March 2026
curl -X GET 'http://localhost:5000/records?type=EXPENSE&category=Food&start_date=2026-03-01&end_date=2026-03-31&page=1&per_page=10' \
  -H "Authorization: Bearer <token>"
```

**Response (200 OK)**:
```json
{
  "records": [
    {
      "id": 1,
      "amount": 500,
      "type": "EXPENSE",
      "category": "Food",
      "date": "2026-03-15",
      "notes": "Grocery shopping",
      "created_at": "2026-04-03T10:00:00"
    }
  ],
  "page": 1,
  "per_page": 10,
  "total": 1,
  "pages": 1
}
```

#### `PUT /records/<id>`
Update a record (ADMIN only).

```bash
curl -X PUT http://localhost:5000/records/1 \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"amount": 600, "category": "Groceries"}'
```

#### `DELETE /records/<id>`
Delete a record (ADMIN only).

```bash
curl -X DELETE http://localhost:5000/records/1 \
  -H "Authorization: Bearer <token>"
```

---

### Dashboard & Analytics

#### `GET /summary` or `GET /dashboard/summary`
Financial summary (VIEWER+).

```bash
curl -X GET http://localhost:5000/summary \
  -H "Authorization: Bearer <token>"
```

**Response (200 OK)**:
```json
{
  "total_income": 10000,
  "total_expense": 2500,
  "net_balance": 7500
}
```

#### `GET /summary/monthly` or `GET /dashboard/trends`
Monthly trends for last 6 months (ANALYST+).

```bash
curl -X GET http://localhost:5000/summary/monthly \
  -H "Authorization: Bearer <token>"
```

**Response (200 OK)**:
```json
[
  {"month": "2026-04", "income": 5000, "expense": 500, "net": 4500},
  {"month": "2026-03", "income": 5000, "expense": 2000, "net": 3000}
]
```

#### `GET /summary/category` or `GET /dashboard/category-breakdown`
Category-wise income and expense breakdown (ANALYST+).

```bash
curl -X GET http://localhost:5000/summary/category \
  -H "Authorization: Bearer <token>"
```

**Response (200 OK)**:
```json
{
  "income": {"Salary": 10000},
  "expense": {"Food": 1500, "Transport": 1000}
}
```

#### `GET /dashboard/recent-transactions`
Latest transactions (VIEWER+).

**Query Parameters**:
- `limit`: Number of records (default: 10)

```bash
curl -X GET 'http://localhost:5000/dashboard/recent-transactions?limit=5' \
  -H "Authorization: Bearer <token>"
```

---

## 🔐 Authentication & Authorization

### JWT Token Flow

1. **Login**: `POST /login` → receive `token`
2. **Usage**: Include in every request: `Authorization: Bearer <token>`
3. **Verification**: `@role_required` middleware checks role and permissions
4. **Token Lifecycle**: Valid until expiration (default: Flask-JWT-Extended settings)

### Role Permissions Matrix

| Endpoint | VIEWER | ANALYST | ADMIN |
|----------|--------|---------|-------|
| `POST /users` | ❌ | ❌ | ✅ |
| `GET /users` | ❌ | ✅ | ✅ |
| `PATCH /users/<id>` | ❌ | ❌ | ✅ |
| `DELETE /users/<id>` | ❌ | ❌ | ✅ |
| `POST /records` | ❌ | ❌ | ✅ |
| `GET /records` | ✅ | ✅ | ✅ |
| `PUT /records/<id>` | ❌ | ❌ | ✅ |
| `DELETE /records/<id>` | ❌ | ❌ | ✅ |
| `GET /summary` | ✅ | ✅ | ✅ |
| `GET /summary/monthly` | ❌ | ✅ | ✅ |
| `GET /summary/category` | ❌ | ✅ | ✅ |
| `GET /dashboard/recent-transactions` | ✅ | ✅ | ✅ |

---

## 🧪 Testing Examples

### Complete User Journey

```bash
# 1. Create admin (first user)
ADMIN_RESPONSE=$(curl -s -X POST http://localhost:5000/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Admin","email":"admin@test.com","password":"pass","role":"ADMIN"}')

# 2. Login as admin
TOKEN=$(curl -s -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"pass"}' | jq -r '.token')

# 3. Create a record
curl -s -X POST http://localhost:5000/records \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"amount":1000,"type":"INCOME","category":"Salary","date":"2026-04-01"}'

# 4. View financial summary
curl -s -X GET http://localhost:5000/summary \
  -H "Authorization: Bearer $TOKEN"

# 5. Create analyst user
curl -s -X POST http://localhost:5000/users \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Analyst","email":"analyst@test.com","password":"pass","role":"ANALYST"}'

# 6. Analyst can view records but not create
ANALYST_TOKEN=$(curl -s -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"analyst@test.com","password":"pass"}' | jq -r '.token')

curl -s -X GET http://localhost:5000/records \
  -H "Authorization: Bearer $ANALYST_TOKEN"

# (This will fail with 403)
curl -s -X POST http://localhost:5000/records \
  -H "Authorization: Bearer $ANALYST_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"amount":500,"type":"EXPENSE","category":"Food"}'
```

---

## 💡 Design Decisions & Tradeoffs

### 1. **SQLite for Data Persistence**
- **Choice**: SQLite instead of MySQL/PostgreSQL
- **Rationale**: Sufficient for evaluation, no external dependencies, easy setup
- **Tradeoff**: Single-threaded writes, less suitable for production scale

### 2. **JWT over Session-Based Auth**
- **Choice**: JWT tokens
- **Rationale**: Stateless, scalable, standard for REST APIs
- **Tradeoff**: Token revocation requires additional logic (not implemented here)

### 3. **Middleware-based RBAC**
- **Choice**: `@role_required` decorator with middleware
- **Rationale**: Clean, reusable, easy to understand
- **Tradeoff**: Role checks only at route level, not at service level

### 4. **Simple Role Model (VIEWER, ANALYST, ADMIN)**
- **Choice**: Three tiers instead of fine-grained permissions
- **Rationale**: Demonstrates access control concept clearly
- **Tradeoff**: Not flexible for complex permission hierarchies

### 5. **Marshmallow for Validation**
- **Choice**: Marshmallow schemas
- **Rationale**: Reduces boilerplate, integrates with SQLAlchemy, handles serialization
- **Tradeoff**: Additional abstraction layer

### 6. **Blueprint Organization**
- **Choice**: Separate blueprints per entity
- **Rationale**: Modular, easy to extend, follows Flask best practices
- **Tradeoff**: Small overhead for simple projects

---

## ⚠️ Assumptions & Limitations

### Assumptions
1. **Unique Email**: Each user has a unique email (enforced at DB level)
2. **Date Format**: Dates are in YYYY-MM-DD format
3. **Numeric Amounts**: Record amounts are positive floats
4. **Single Time Zone**: No timezone handling (uses local server time)
5. **No Concurrency**: SQLite is not suitable for high concurrent writes

### Limitations
1. **No Token Revocation**: Logout doesn't invalidate tokens
2. **No Audit Logging**: Changes are not tracked/logged
3. **No Soft Deletes**: Deleted records are permanently removed
4. **No User Groups/Teams**: Each user has a single role
5. **Limited Filtering**: No nested/complex query combinations
6. **No Caching**: Every request hits the database
7. **No Rate Limiting**: No protection against API abuse

---

## 🛠️ Future Enhancements

If this were production code:

1. **Database Migration**: Alembic for schema versioning
2. **Logging & Monitoring**: Structured logging + error tracking
3. **Unit Tests**: pytest with fixtures for models, routes, middleware
4. **API Versioning**: `/v1/`, `/v2/` for backward compatibility
5. **Caching Layer**: Redis for summary endpoints
6. **Soft Deletes**: Track deletion history
7. **Audit Trail**: Log all changes with timestamps and user info
8. **Input Sanitization**: Additional protection against injection
9. **Rate Limiting**: Flask-Limiter for API protection
10. **Async Processing**: Celery for heavy computations

---

## 📞 Support & Maintenance

### Common Issues

**Q: "ModuleNotFoundError: No module named 'flask'"**
- A: Ensure virtual environment is activated and `pip install -r requirements.txt` was run

**Q: "Port 5000 already in use"**
- A: Either kill the existing process or run with `python app.py --port 5001`

**Q: "No such table: user"**
- A: Database auto-creates on first run. Delete `instance/finance.db` and restart

**Q: "Authentication required" error**
- A: Ensure JWT token is included in header: `Authorization: Bearer <token>`

---

## 📄 License

This project is provided for evaluation purposes.

---

## 👤 Author

Backend Development Exercise

---

**Last Updated**: April 3, 2026
