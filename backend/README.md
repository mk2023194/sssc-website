# SSSC Backend

This folder contains the server-side application for South Sudan Students Connect (SSSC).

## Responsibilities

- Member registration and secure login
- Student profiles
- Community discussions and comments
- Scholarships and opportunity listings
- Events and announcements
- Administrative moderation and management
- Contact and support submissions

## Planned API areas

- `/api/auth` — registration, login, logout and password reset
- `/api/students` — student profiles
- `/api/community` — discussions, posts and comments
- `/api/scholarships` — scholarship listings
- `/api/opportunities` — opportunities
- `/api/events` — events
- `/api/admin` — protected administration functions

## Development status

Backend scaffolding only. No API server, database connection, authentication, or production secrets have been added yet. These will be implemented and tested in separate steps before connecting the frontend.

## Security requirements

- Store credentials as environment variables; never commit secrets.
- Hash passwords using a modern password-hashing algorithm.
- Validate and sanitize incoming data.
- Protect private routes with authentication and role-based authorization.
- Use HTTPS and secure session/token handling in production.

## Next implementation steps

1. Select the backend framework and hosting environment.
2. Add the application entry point and dependency manifest.
3. Configure the database using environment variables.
4. Implement authentication and student accounts.
5. Add the remaining API modules and connect the website forms.
