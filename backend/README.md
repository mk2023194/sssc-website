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
- PostgreSQL (SQLite is used by default for local development)
- SQLAlchemy + Flask-Migrate
- JWT authentication and Werkzeug password hashing

## Run locally

From the repository root:

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app app db init
flask --app app db migrate -m "Initial database"
flask --app app db upgrade
flask --app app run --debug
```

The API health endpoint is `GET /api/health`.

If a migrations folder is already committed, run only `flask --app app db migrate` and `flask --app app db upgrade`.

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

## Configuration

Copy `.env.example` to `.env`. Set unique, randomly generated `SECRET_KEY` and `JWT_SECRET_KEY` values and configure `DATABASE_URL` for PostgreSQL before deployment. Set `FRONTEND_ORIGINS` to the exact frontend origins. Never commit real credentials.

## Before production

Configure HTTPS, managed PostgreSQL backups, rate limiting, email verification and password reset, abuse reporting/moderation, audit logs, pagination, monitoring and a tested deployment environment. The current implementation is a foundation and has not yet been security-audited or connected to the public frontend.
