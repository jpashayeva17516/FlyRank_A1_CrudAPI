# Task API

A small CRUD API for managing a to-do list, built for the FlyRank Internship
Backend Track — Week 2, Assignment A1. Tasks live in memory (no database yet);
restarting the server resets the data.

## Install & run

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Then open **http://localhost:8000/docs** for interactive Swagger UI, or hit
the API directly with `curl` (examples below).

## Endpoints

| Method | Path          | Meaning                          | Success | Errors             |
|--------|---------------|-----------------------------------|---------|---------------------|
| GET    | `/`           | API info                          | 200     | —                   |
| GET    | `/health`     | Health check                      | 200     | —                   |
| GET    | `/tasks`      | List all tasks (supports `?done=`, `?search=`, `?limit=`, `?offset=`) | 200 | — |
| GET    | `/tasks/{id}` | Get one task                      | 200     | 404 unknown id      |
| POST   | `/tasks`      | Create a task (`{"title": "..."}`)| 201     | 400 missing/empty title |
| PUT    | `/tasks/{id}` | Update title and/or done          | 200     | 400 empty body · 404 unknown id |
| DELETE | `/tasks/{id}` | Delete a task                     | 204     | 404 unknown id      |
| GET    | `/stats`      | `{total, done, open}` counts      | 200     | —                   |
| POST   | `/reset`      | Restore the 3 example tasks       | 200     | —                   |

## Example — curl

```bash
curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
```

Example response:

```text
HTTP/1.1 201 Created
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Swagger UI

`/docs` lists every endpoint with a "Try it out" button that sends real
requests — no curl needed.

![Swagger UI screenshot](swagger-screenshot.png)
<!-- Replace with your own screenshot: run the server, open /docs, run the
     full CRUD cycle through "Try it out", then screenshot the page. -->

## The mortality experiment

Create a few tasks, restart the server, `GET /tasks` again — the tasks you
added are gone; only the 3 seeded ones remain. That's because everything
lives in a plain Python list in memory, not on disk. The moment the process
restarts, that list is rebuilt from scratch. This is exactly why Week 3
introduces a real database: something that survives a restart.

## AI vs me

**My prompt:**

Create a FastAPI CRUD API for a to-do list with in-memory storage, five CRUD endpoints, a health endpoint, stats and reset endpoints, and JSON error responses for validation and not-found cases. Use Pydantic models for create and update payloads, keep the code simple and readable, and make sure the Swagger docs show the endpoints clearly.

**What the AI did better:**

- It added response models and explicit OpenAPI-friendly summaries for each endpoint.
- It used a cleaner, more structured Pydantic model layout with separate base/create/update classes.
- It kept the generated version concise and easy to read.

**What it got wrong or ignored:**

- It did not include the extra query-parameter filtering and pagination support for `GET /tasks`.
- It used a simpler error payload for missing tasks (`"Task not found"`) instead of the more specific `{ "error": ... }` shape required here.
- It omitted the custom validation error handler that makes input failures return a consistent JSON error object.

**What my prompt forgot to specify:**

- I should have explicitly required the custom `{"error": ...}` error response format for 400/404 cases.
- I should have asked for the extra `/stats`, `/reset`, and filtering/pagination behavior on `/tasks`.
- I should have requested the exact Swagger and README documentation details that the assignment expects.
