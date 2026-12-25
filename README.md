# TeamBoard – B2B Knowledge Base API

A B2B knowledge base REST API built with Django REST Framework and PostgreSQL, featuring JWT authentication, role-based access control, keyword-based search, automated company provisioning and usage analytics.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend programming |
| Django | Web framework |
| Django REST Framework | REST API development |
| PostgreSQL 16 | Relational database |
| SimpleJWT | JWT authentication |
| Docker Compose | Database containerization |
| Django ORM | Database operations |
| Postman | API testing |
| Git and GitHub | Version control |

## Features

- Company registration and authentication
- Automatic company creation using Django signals
- Secure API key generation
- JWT-based authentication
- Role-based access control for clients and administrators
- Case-insensitive knowledge base search
- Atomic query logging
- Admin-only usage analytics
- Idempotent knowledge base seeding
- Environment-based configuration
- Dockerized PostgreSQL database

## Project Structure

```text
TeamBoard/
├── api/
│   ├── management/
│   │   └── commands/
│   │       └── seed_kb.py
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── docs/
│   ├── screenshots/
│   └── TeamBoard.postman_collection.json
├── .env.example
├── .gitignore
├── compose.yaml
├── manage.py
├── requirements.txt
└── README.md
```

## Database Design

| Model | Responsibility |
|---|---|
| User | Authentication and credentials |
| Company | Company profile, role and API key |
| KBEntry | Knowledge base questions and answers |
| QueryLog | Search history, result counts and timestamps |

### Relationships

- User to Company — One-to-One
- Company to QueryLog — One-to-Many

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/prarahul/teamboard-kb-api.git
cd teamboard-kb-api
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Configure the following values in `.env`.

```env
SECRET_KEY=your_generated_django_secret_key
DEBUG=True

DB_NAME=teamboard_db
DB_USER=teamboard_user
DB_PASSWORD=your_secure_database_password
DB_HOST=127.0.0.1
DB_PORT=5435
```

Generate a random secret using Python.

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Generate separate values for the secret key and database password.

### 5. Start PostgreSQL

```bash
docker compose up -d
```

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Seed the knowledge base

```bash
python manage.py seed_kb
```

The command populates 15 knowledge base entries across five categories and can be executed repeatedly without creating duplicate entries.

### 8. Start the development server

```bash
python manage.py runserver 127.0.0.1:8001
```

Base URL

```text
http://127.0.0.1:8001
```

## API Endpoints

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| POST | `/api/auth/register/` | Public | Register a company |
| POST | `/api/auth/login/` | Public | Generate JWT access token |
| POST | `/api/kb/query/` | JWT | Search knowledge base |
| GET | `/api/admin/usage-summary/` | Admin JWT | Retrieve usage analytics |

## API Documentation

### Register a Company

`POST /api/auth/register/`

```json
{
    "username": "acmecorp",
    "password": "ExamplePassword123!",
    "company_name": "Acme Corp",
    "email": "dev@example.com"
}
```

Expected response — `201 Created`

```json
{
    "username": "acmecorp",
    "company_name": "Acme Corp",
    "api_key": "<generated_api_key>",
    "access": "<jwt_access_token>"
}
```

### Login

`POST /api/auth/login/`

```json
{
    "username": "acmecorp",
    "password": "ExamplePassword123!"
}
```

Expected response — `200 OK`

```json
{
    "access": "<jwt_access_token>",
    "company_name": "Acme Corp",
    "api_key": "<api_key>"
}
```

### Query Knowledge Base

`POST /api/kb/query/`

Authorization header

```http
Authorization: Bearer <access_token>
```

Request body

```json
{
    "search": "how to use select_related"
}
```

The endpoint searches both question and answer fields using case-insensitive matching.

Each valid search creates a query log, including searches that return zero results.

### Admin Usage Summary

`GET /api/admin/usage-summary/`

Authorization header

```http
Authorization: Bearer <admin_token>
```

Example response

```json
{
    "total_queries": 3,
    "active_companies": 1,
    "top_search_terms": [
        {
            "search_term": "xyznonexistentkeyword987654",
            "count": 2
        },
        {
            "search_term": "how to use select_related",
            "count": 1
        }
    ]
}
```

## Creating an Administrator

Open the Django shell.

```bash
python manage.py shell
```

Run the following Python code.

```python
from django.contrib.auth.models import User
from api.models import Company
from getpass import getpass

admin_user = User.objects.create_user(
    username="teamboard_admin",
    email="admin@example.com",
    password=getpass("Enter admin password: ")
)

company = Company.objects.get(user=admin_user)
company.company_name = "TeamBoard Administration"
company.role = Company.Role.ADMIN
company.save()
```

Log in using the administrator credentials to obtain an admin JWT.

## API Screenshots

### 1. Knowledge Base Search

Authenticated search returning two matching knowledge base entries.

![Knowledge Base Search](docs/screenshots/search-results.png)

### 2. Search Without Matching Results

The API returns an empty results list with HTTP 200. All 11 Postman assertions passed for this request.

![No Matching Results](docs/screenshots/zero-results.png)

### 3. Role-Based Access Control

Client users receive HTTP 403 when attempting to access administrator analytics.

![Client Access Denied](docs/screenshots/client-denied.png)

### 4. Admin Usage Analytics

Administrators can retrieve total queries, active companies and the most frequently searched terms.

![Admin Usage Summary](docs/screenshots/admin-summary.png)

## Postman Testing

[Download Postman Collection](docs/TeamBoard.postman_collection.json)

Import the collection into Postman and configure the required variables.

| Variable | Value |
|---|---|
| base_url | http://127.0.0.1:8001 |
| access_token | Client JWT |
| admin_token | Administrator JWT |

### Test Scenarios

| # | Scenario | Expected Result |
|---|---|---|
| 01 | Register new company | 201 Created |
| 02 | Duplicate username | 400 Bad Request |
| 03 | Valid login | 200 OK |
| 04 | Incorrect password | 401 Unauthorized |
| 05 | Query without token | 401 Unauthorized |
| 06 | Query with matching results | 200 OK |
| 07 | Query without matching results | 200 OK |
| 08 | Missing search field | 400 Bad Request |
| 09 | Usage summary with client token | 403 Forbidden |
| 10 | Usage summary with admin token | 200 OK |
| 11 | Verify query logs in PostgreSQL | Database records exist |

## Database Verification

Connect to the PostgreSQL container.

```bash
docker exec -it teamboard-postgres psql -U teamboard_user -d teamboard_db
```

Verify query logs and company relationships.

```sql
SELECT
    q.id,
    c.company_name,
    q.search_term,
    q.results_count,
    q.queried_at
FROM api_querylog AS q
JOIN api_company AS c
    ON q.company_id = c.id
ORDER BY q.id DESC;
```

## Security and Data Integrity

- JWT authentication for protected endpoints
- Custom role-based permissions
- Randomly generated API keys
- Django password hashing
- Environment-based secret management
- Atomic database transactions for query logging
- Serializer-based input validation

## Author

**Rahul Kumar**

- [GitHub](https://github.com/prarahul)
- [LinkedIn](https://www.linkedin.com/in/rahul-kumar-445b2b227/)
