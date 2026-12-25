# TeamBoard – B2B Knowledge Base API

TeamBoard is a Django REST Framework backend that enables companies
to register, authenticate, search a centralized technical knowledge
base, and track API usage through an administrator dashboard.

The platform supports JWT authentication, automated API key generation,
role-based access control, transactional query logging, and usage
analytics using PostgreSQL.

## Features

- Company registration and authentication
- Automatic company profile creation using Django signals
- Secure random API key generation
- JWT-based authentication
- Role-based access control (RBAC)
- Case-insensitive knowledge base search
- Atomic transaction-based query logging
- Zero-result query tracking
- Administrator usage analytics
- Top five most searched terms
- Dockerized PostgreSQL database
- Repeatable knowledge base seeding
- Postman collection with 11 verification scenarios

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| Django 6.1.4 | Backend framework |
| Django REST Framework | REST API development |
| SimpleJWT | JWT authentication |
| PostgreSQL 16 | Relational database |
| Psycopg 3 | PostgreSQL database adapter |
| Docker Compose | Database container management |
| Python-dotenv | Environment configuration |
| Postman | API testing |

## Project Structure

```text
teamboard-kb-api/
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
│   └── TeamBoard.postman_collection.json
├── .env.example
├── .gitignore
├── compose.yaml
├── manage.py
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.12
- Git
- Docker Desktop with Docker Compose
- Postman
- pgAdmin 4 (optional for database inspection)

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/prarahul/teamboard-kb-api.git
cd teamboard-kb-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

Windows PowerShell

```powershell
Copy-Item .env.example .env
```

Linux or macOS

```bash
cp .env.example .env
```

Configure the following values.

```env
SECRET_KEY=your_generated_django_secret_key
DEBUG=True

DB_NAME=teamboard_db
DB_USER=teamboard_user
DB_PASSWORD=your_generated_database_password
DB_HOST=127.0.0.1
DB_PORT=5435
```

Generate a random Django secret key.

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Generate a random database password.

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Replace both placeholder values before starting the application.

The `.env` file is excluded from version control.

### 5. Start PostgreSQL

Ensure Docker Desktop is running.

```bash
docker compose up -d --wait
```

Check container status.

```bash
docker compose ps
```

### 6. Apply database migrations

```bash
python manage.py migrate
```

Verify migrations.

```bash
python manage.py showmigrations api
```

### 7. Seed the knowledge base

```bash
python manage.py seed_kb
```

The management command populates 15 technical questions and answers
across five categories.

| Category | Entries |
|---|---:|
| API | 3 |
| Database | 3 |
| Cloud | 3 |
| Framework | 3 |
| General | 3 |
| Total | 15 |

The command uses `update_or_create()` to support repeated execution
without duplicating existing seed questions.

### 8. Start the development server

```bash
python manage.py runserver 127.0.0.1:8001
```

Base URL

```text
http://127.0.0.1:8001
```

## Database Models

### Company

Stores registered company details, API keys and access roles.

- One-to-one relationship with Django User
- Unique API key
- Default CLIENT role
- Automatic creation timestamp

### KBEntry

Stores technical questions and answers categorized into API,
Database, Cloud, Framework and General.

### QueryLog

Tracks every valid knowledge base search.

- Company reference
- Search term
- Number of matching results
- Query timestamp

## API Endpoints

| Method | Endpoint | Authentication | Success |
|---|---|---|---|
| POST | `/api/auth/register/` | Public | 201 |
| POST | `/api/auth/login/` | Public | 200 |
| POST | `/api/kb/query/` | JWT | 200 |
| GET | `/api/admin/usage-summary/` | ADMIN JWT | 200 |

Protected endpoints require the following HTTP header.

```http
Authorization: Bearer <access_token>
```

## API Documentation

### 1. Register a Company

```http
POST /api/auth/register/
```

Request body

```json
{
    "username": "acmecorp",
    "password": "securepass123",
    "company_name": "Acme Corp",
    "email": "dev@acmecorp.com"
}
```

Success response (201 Created)

```json
{
    "username": "acmecorp",
    "company_name": "Acme Corp",
    "api_key": "<generated_api_key>",
    "access": "<jwt_access_token>"
}
```

Duplicate usernames return HTTP 400.

### 2. Login

```http
POST /api/auth/login/
```

Request body

```json
{
    "username": "acmecorp",
    "password": "securepass123"
}
```

Success response (200 OK)

```json
{
    "access": "<jwt_access_token>",
    "company_name": "Acme Corp",
    "api_key": "<generated_api_key>"
}
```

Incorrect credentials return HTTP 401.

### 3. Query Knowledge Base

```http
POST /api/kb/query/
```

Requires JWT authentication.

Request body

```json
{
    "search": "how to use select_related"
}
```

Example response (200 OK, answers abbreviated)

```json
{
    "search": "how to use select_related",
    "count": 2,
    "results": [
        {
            "id": "4",
            "question": "What is select_related in Django ORM?",
            "answer": "Django select_related performs a SQL JOIN...",
            "category": "database"
        },
        {
            "id": "5",
            "question": "What is the difference between select_related and prefetch_related?",
            "answer": "Understanding how to use select_related...",
            "category": "database"
        }
    ]
}
```

A search without matching records returns HTTP 200.

```json
{
    "search": "xyznonexistentkeyword987654",
    "count": 0,
    "results": []
}
```

Every valid search is logged, including searches returning zero results.

Missing or blank search fields return HTTP 400.

### 4. Admin Usage Summary

```http
GET /api/admin/usage-summary/
```

Requires a JWT belonging to a company with the ADMIN role.

Example response (200 OK)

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

A CLIENT attempting to access this endpoint receives HTTP 403.

```json
{
    "detail": "Only administrators can access this endpoint."
}
```

## Administrator Setup

Create a separate administrator account for local testing.

```bash
python manage.py shell
```

Execute the following Python code.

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

exit()
```

Run this setup once per database.

Authenticate through `/api/auth/login/` using the newly created
administrator credentials to obtain an administrator JWT.

Administrator access is determined by `Company.role`, independently
of Django's `is_staff` and `is_superuser` flags.

## Implementation Highlights

### Automatic Company Creation

A `pre_save` signal captures `instance._state.adding` before Django
updates the instance state.

A `post_save` signal creates the company profile and generates an
API key using `secrets.token_urlsafe(32)`.

Signals are registered through `AppConfig.ready()`.

### Authentication and Authorization

- Global JWT authentication
- Public registration and login endpoints
- 60-minute access token lifetime
- Custom IsAdminUser permission
- Authenticated company identification through request.user.company

### Search and Transaction Management

Knowledge base searches use Django Q objects with case-insensitive
matching across question and answer fields.

Search execution and QueryLog creation are enclosed within
`transaction.atomic()`.

### Usage Analytics

The usage summary uses Django ORM aggregation.

- `aggregate()` and `Count()` for total queries
- `values().distinct().count()` for active companies
- `values().annotate()` for grouped search term frequencies
- Descending ordering with a five-result limit

## Postman Collection

The Postman collection is available here.

[TeamBoard Postman Collection](docs/TeamBoard.postman_collection.json)

### Running the collection

1. Start PostgreSQL and the Django development server.
2. Apply migrations and seed the knowledge base.
3. Create the administrator account.
4. Import the JSON collection into Postman.
5. Set `baseUrl` to `http://127.0.0.1:8001`.
6. Log in separately using the administrator credentials.
7. Set `adminToken` to the returned administrator access token locally.
8. Execute requests 01–10 in order using Collection Runner.
9. Perform the database verification in scenario 11.

The collection generates unique client credentials for each run.

### Test Scenarios

| No. | Scenario | Expected Result |
|---|---|---|
| 01 | Register new company | 201 |
| 02 | Duplicate username | 400 |
| 03 | Valid login | 200 |
| 04 | Incorrect password | 401 |
| 05 | Query without JWT | 401 |
| 06 | Query with matching results | 200 |
| 07 | Query with zero matches | 200 |
| 08 | Missing search field | 400 |
| 09 | CLIENT usage summary | 403 |
| 10 | ADMIN usage summary | 200 |
| 11 | Verify QueryLog records | Database verification |

## Database Verification

Connect to PostgreSQL using pgAdmin or the Docker terminal.

```bash
docker exec -it teamboard-postgres psql -U teamboard_user -d teamboard_db
```

Verify query records using the following SQL.

```sql
SELECT
    q.id,
    c.company_name,
    q.company_id,
    q.search_term,
    q.results_count,
    q.queried_at
FROM api_querylog AS q
JOIN api_company AS c
    ON q.company_id = c.id
ORDER BY q.id DESC;
```

Verify the most frequently searched terms.

```sql
SELECT
    search_term,
    COUNT(*) AS count
FROM api_querylog
GROUP BY search_term
ORDER BY count DESC, search_term
LIMIT 5;
```

## HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Company created |
| 400 | Invalid input or duplicate username |
| 401 | Invalid credentials, missing or expired JWT |
| 403 | Insufficient permissions |
| 405 | Unsupported HTTP method for an authorized request |

## Development Checks

```bash
python manage.py check
python manage.py makemigrations --check
python -m pip check
```

## Stop PostgreSQL

```bash
docker compose down
```

The named Docker volume preserves database records between restarts.

## Author

**Rahul Kumar**

Integrated B.Tech in Computer Science and Engineering and
M.Tech in Artificial Intelligence

Rajiv Gandhi Institute of Petroleum Technology (RGIPT)

- [GitHub](https://github.com/prarahul)
- [LinkedIn](https://www.linkedin.com/in/rahul-kumar-445b2b227/)
- [Portfolio](https://rahulpra.netlify.app/)
