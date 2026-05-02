# AGENTS.md

## Project Scope

This file applies to the entire `makeflow` repository.

Makeflow is a Dockerized demo application with:

- `frontend/`: plain HTML, CSS, and JavaScript served by nginx.
- `backend/`: Python FastAPI API, assignment worker, SQLAlchemy models, and seed data.
- `docker-compose.yml`: local runtime for frontend, backend, worker, Postgres/PostGIS, and Redis.

Make changes inside this repository folder only.

## Working Agreements

- Keep edits focused on the requested behavior.
- Do not rewrite unrelated files or revert user changes.
- Preserve the existing simple stack: static frontend, FastAPI backend, Docker Compose runtime.
- Prefer clear, conventional names for new files, modules, endpoints, functions, and UI elements.
- Keep generated caches, local databases, secrets, and environment-specific files out of committed changes.
- Treat `.env` as local configuration and do not expose secret values in docs or code.
- When changing backend behavior, update related schemas, routes, services, and models together.
- When changing frontend behavior, keep shared API calls in `frontend/js/api.js` and page-specific logic in the matching page script.

## Run

From the repository root:

```bash
docker compose up --build
```

Open:

- Store: `http://localhost:3000`
- Unit dashboard: `http://localhost:3000/unit/dashboard.html`
- Admin dashboard: `http://localhost:3000/admin/dashboard.html`
- API docs: `http://localhost:18010/docs`
- Health check: `http://localhost:18010/health`

## Build And Verification

Before handing work back, run the checks that fit the change:

```bash
docker compose config
python -m unittest discover -s backend/tests
```

For runtime verification, run:

```bash
docker compose up --build
```

Then verify the demo flow:

1. Place an order from the store.
2. Turn on a manufacturing unit heartbeat from the unit dashboard.
3. Confirm the admin dashboard shows unit availability and assignments.
4. Accept an assignment from the unit dashboard.
5. Update production status and confirm tracking reflects the change.

## Backend Notes

- App entrypoint: `backend/app/main.py`.
- Database setup: `backend/app/database.py`.
- Settings: `backend/app/config.py`.
- Seed data: `backend/app/seed.py`.
- Route modules live under `backend/app/modules/*/routes.py`.
- Domain models live under `backend/app/modules/*/models.py`.
- Shared orchestration logic belongs in `backend/app/services/`.
- Background assignment processing belongs in `backend/app/workers/`.

## Frontend Notes

- Shared styles: `frontend/css/common.css`.
- Shared API client: `frontend/js/api.js`.
- Store page: `frontend/index.html` and `frontend/js/store.js`.
- Tracking page: `frontend/tracking.html` and `frontend/js/tracking.js`.
- Unit dashboard: `frontend/unit/dashboard.html` and `frontend/js/unit.js`.
- Admin dashboard: `frontend/admin/dashboard.html` and `frontend/js/admin.js`.

Keep the UI practical and operational. This project is a manufacturing/order workflow tool, so prioritize clear status, quick scanning, and predictable controls.
