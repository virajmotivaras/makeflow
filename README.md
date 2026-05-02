# Makeflow

Makeflow is a plain HTML/CSS/JavaScript frontend with a Python FastAPI backend for routing clothing orders to the nearest online manufacturing unit.

## Run Locally

Install Docker Desktop, then run:

```bash
docker compose up --build
```

Open:

- Store: http://localhost:3000
- Unit dashboard: http://localhost:3000/unit/dashboard.html
- Admin dashboard: http://localhost:3000/admin/dashboard.html
- API docs: http://localhost:18010/docs

The backend creates tables and seeds sample products and manufacturing units on startup.

## Demo Flow

1. Open the store and place an order.
2. Open the unit dashboard.
3. Select a unit and switch heartbeat on.
4. Open the admin dashboard to see unit availability and order assignments.
5. Accept an assignment from the unit dashboard.
6. Send production status updates and track them from the customer page.
