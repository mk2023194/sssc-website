# SSSC Backend API

Flask REST API for South Sudan Students Connect. This is an initial functional backend implementation; production deployment and frontend integration are separate steps.

## Modules implemented

1. **Registration and login** — student registration, password hashing, JWT login, current-user profile read/update.
2. **Student profiles** — profile fields for country, university, course and bio.
3. **Community discussions** — authenticated post creation, public post listing, comments.
4. **Scholarships and opportunities** — public published listings; admin-managed creation and editing.
5. **Events and announcements** — public event listing; admin event creation.
6. **Administration** — admin dashboard counts, user listing and role management, listing/event management, contact inbox.

Contact form submissions are stored in the database. Email delivery is not configured.

## Technology

- Python 3.11+
- Flask REST API
- PostgreSQL with psycopg 3 (SQLite fallback for quick local experiments)
- SQLAlchemy + Flask-Migrate
- JWT authentication and Werkzeug password hashing

## Start PostgreSQL locally with Docker

Install Docker Desktop, then from the repository root run:

```bash
docker compose -f backend/docker-compose.yml up -d
```

This starts a local PostgreSQL database named `sssc` on port `5432`. The local development credentials in the compose file are for development only; change them before using any shared environment. Do not expose this database publicly.

## Run the Flask API locally

From the repository root:

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and ensure `DATABASE_URL` matches the local Docker database. Then run:

```bash
flask --app app db init
flask --app app db migrate -m "Initial database"
flask --app app db upgrade
flask --app app run --debug
```

If a `migrations` folder is already present, do not run `db init` again; use `flask --app app db migrate` and `flask --app app db upgrade`.

The API health endpoints are:
- `GET /api/health` — API process check
- `GET /api/health/database` — verifies a real database connection

## Create the first administrator

After the database is initialized:

```bash
flask --app app create-admin
```

This prompts for the administrator name, email and password. Public registration always creates a student account; it cannot assign administrator privileges.

## Main endpoints

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/register` | Public |
| POST | `/api/auth/login` | Public |
| GET/PATCH | `/api/auth/me` | Signed-in user |
| GET/POST | `/api/community/posts` | Read public / create signed-in |
| GET/POST | `/api/community/posts/{id}/comments` | Read public / create signed-in |
| GET | `/api/scholarships` | Public |
| GET | `/api/opportunities` | Public |
| GET | `/api/events` | Public |
| POST | `/api/contact` | Public |
| GET | `/api/admin/dashboard` | Admin |
| GET | `/api/admin/users` | Admin |
| PATCH | `/api/admin/users/{id}/role` | Admin |
| POST/PATCH | `/api/admin/listings[/{id}]` | Admin |
| POST | `/api/admin/events` | Admin |
| GET | `/api/admin/contact-messages` | Admin |

For protected endpoints, send `Authorization: Bearer <access_token>`.

## Hosted PostgreSQL configuration

For production, create a managed PostgreSQL database with your chosen provider. Copy its connection string into the backend hosting provider's environment variables as `DATABASE_URL`. The application normalizes standard `postgres://` and `postgresql://` URLs for psycopg 3. Keep the connection string private and enable the provider's TLS/SSL connection settings. Never commit credentials to GitHub.

Also set `APP_ENV=production`, unique randomly generated `SECRET_KEY` and `JWT_SECRET_KEY`, `DATABASE_URL`, and the exact allowed `FRONTEND_ORIGINS` (for the current GitHub Pages site, the origin is `https://mk2023194.github.io`). The app refuses to start in production when required secrets/database/origin settings are missing or development secrets are still in use. Run database migrations as a deployment/release step before serving traffic. Community author profiles deliberately omit account email addresses; email and role are returned only in authenticated self/admin account responses.

## Before production

Configure HTTPS, managed PostgreSQL backups, rate limiting, email verification and password reset, abuse reporting/moderation, audit logs, pagination, monitoring and a tested deployment environment. The current implementation is a foundation and has not yet been security-audited, deployed to a backend host, or connected to the public frontend. Configure rate limiting, email verification and password reset, abuse reporting/moderation, audit logs, pagination, monitoring and a tested deployment environment before a public launch.
