# Makeflow

Makeflow is a plain HTML/CSS/JavaScript frontend with Python FastAPI services for routing clothing orders to edge manufacturing units.

The demo is split like this:

```text
Central server
  - backend: Order, Unit, Assignment, Catalog, Tracking APIs
  - postgres: central operational database
  - redis: cache/worker support

Manufacturing unit servers
  - production-unit-a: local Production Service example instance
  - production-unit-b: local Production Service example instance
  - production-unit-c: local Production Service example instance
  - each production service has its own local SQLite database volume
```

Each Production Service generates or persists its own `unit_code`, then registers itself with the central Unit Service on startup. The compose file only provides operational metadata such as location, capabilities, and the URLs needed for the demo.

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
- Production Unit A: http://localhost:18101/health
- Production Unit B: http://localhost:18102/health
- Production Unit C: http://localhost:18103/health

The backend creates tables and seeds sample products and manufacturing units on startup.

## Demo Flow

1. Open the store and place an order.
2. Open the unit dashboard.
3. Select a unit and send heartbeat. The browser calls that unit's Production Service.
4. Place an order from the store. The central Assignment Service dispatches a production job to the selected unit service.
5. Accept the local production job from the unit dashboard.
6. Send production status updates. The local Production Service syncs them back to the central backend.
7. Track the order from the customer tracking page.
