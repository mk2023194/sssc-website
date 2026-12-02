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


## SSSC administrator dashboard

The public dashboard is hosted with the GitHub Pages frontend at:

`https://mk2023194.github.io/sssc-website/admin.html`

The dashboard uses the Flask API and requires a user whose database role is `admin`. New public registrations are always assigned the `student` role. Do not promote an account by editing a public registration request.

Create the first administrator from a trusted local environment after the database is connected and migrations have been applied:

```bash
cd backend
flask --app app db upgrade
flask --app app create-admin
```

The command prompts for the administrator's name, email, and password. Keep the password private. Do not add administrator credentials to GitHub or frontend source files.

The dashboard provides protected access to:
- Overview counts
- Student account list and role changes
- Scholarship and opportunity publishing and deletion
- Event publishing and deletion
- Community post moderation
- Contact message inbox

## Frontend/API integration

The static website's `script.js` calls the API at `https://sssc-api-0nwo.onrender.com/api`. If the Render service URL changes, update `API_BASE_URL` in `script.js` and `API_BASE` in `admin.js`.

The browser uses a short-lived tab session token for member sign-in. Admin endpoints require a valid JWT for a user with the `admin` role. The frontend origin must be included in Render's `FRONTEND_ORIGINS` variable.

The frontend integration is committed, but live database-backed features remain unavailable until Render has a valid private `DATABASE_URL` and the API deployment is healthy. Once the Neon connection is configured, run database migrations before creating the first admin account.


## Student member dashboard

The student dashboard is available at `https://mk2023194.github.io/sssc-website/student.html` and is linked from the public website. Members sign in using the same account created through `/api/auth/register` or `/api/auth/login`.

Features include:
- View and update full name, country, university, programme and biography through `PATCH /api/auth/me`.
- Change password through authenticated `POST /api/auth/change-password` (minimum 10 characters; current password required).
- View community discussions, create posts and comment on posts.
- Browse published scholarships and opportunities, save them, and remove saved items.
- Browse published events, register, view registrations and cancel registrations.
- Review account role, email and membership date.

New database models add `saved_listing` and `event_registration`, each with a unique constraint preventing duplicate saves or event registrations for the same member.

### Required database migration before enabling the new features

The Neon database must be reachable from a trusted deployment environment before running migrations. After restoring Render's private `DATABASE_URL`, run these commands from the `backend` directory in a trusted local environment configured with the same database URL:

```bash
flask --app app db migrate -m "Add student saved listings and event registrations"
flask --app app db upgrade
```

Review the generated migration before applying it to production. Do not commit database passwords or connection strings. The new dashboard pages can be deployed as static frontend assets, but saved opportunities, event registrations, profile updates, and other database operations require the migration and a healthy API/database connection.
