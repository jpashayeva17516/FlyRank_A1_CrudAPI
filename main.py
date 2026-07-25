"""
Task API — FlyRank Internship, Backend Track, Week 2, Assignment A1
A small in-memory CRUD API for managing a to-do list.

Run with:  uvicorn main:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, field_validator
from typing import Optional

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A small CRUD API for managing a to-do list — built for FlyRank W2/A1.",
)

# ---------------------------------------------------------------------------
# Stage 2: in-memory "database" — just a Python list, gone on restart.
# ---------------------------------------------------------------------------
tasks = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Write README", "done": False},
    {"id": 3, "title": "Push to GitHub", "done": True},
]
next_id = 4  # simple counter so ids never collide, even after deletes


def find_task(task_id: int):
    return next((t for t in tasks if t["id"] == task_id), None)


# ---------------------------------------------------------------------------
# Request/response models — Pydantic gives us free validation (Stage 3/4).
# ---------------------------------------------------------------------------
class TaskCreate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("title must not be empty")
        return v


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

    @field_validator("title")
    @classmethod
    def title_not_empty_if_present(cls, v):
        if v is not None and not v.strip():
            raise ValueError("title must not be empty")
        return v


# ---------------------------------------------------------------------------
# Stage 1: root + health
# ---------------------------------------------------------------------------
@app.get("/", summary="API info", description="Describes this API and its endpoints.")
def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks", "/tasks/{id}", "/health", "/stats", "/reset"],
    }


@app.get("/health", summary="Health check", description="Returns ok if the server is alive.")
def health():
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# Stage 2: Read — list + single, with 404
# Extras: ?done=true / ?search=milk filtering, ?limit=&offset= pagination
# ---------------------------------------------------------------------------
@app.get("/tasks", summary="List tasks", description="Returns all tasks, optionally filtered/paginated.")
def list_tasks(
    done: Optional[bool] = None,
    search: Optional[str] = None,
    limit: Optional[int] = None,
    offset: int = 0,
):
    result = tasks

    if done is not None:
        result = [t for t in result if t["done"] == done]

    if search:
        needle = search.lower()
        result = [t for t in result if needle in t["title"].lower()]

    result = result[offset:]
    if limit is not None:
        result = result[:limit]

    return result


@app.get("/tasks/{task_id}", summary="Get one task", description="Returns a single task by id, or 404.")
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


# ---------------------------------------------------------------------------
# Stage 3: Create
# ---------------------------------------------------------------------------
@app.post("/tasks", status_code=201, summary="Create a task", description="Creates a new task from {title}.")
def create_task(body: TaskCreate):
    global next_id
    task = {"id": next_id, "title": body.title, "done": False}
    tasks.append(task)
    next_id += 1
    return task


# ---------------------------------------------------------------------------
# Stage 4: Update + Delete
# ---------------------------------------------------------------------------
@app.put("/tasks/{task_id}", summary="Update a task", description="Replaces title and/or done for a task.")
def update_task(task_id: int, body: TaskUpdate):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    if body.title is None and body.done is None:
        raise HTTPException(status_code=400, detail="Provide at least one of: title, done")

    if body.title is not None:
        task["title"] = body.title
    if body.done is not None:
        task["done"] = body.done

    return task


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task", description="Removes a task by id.")
def delete_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    tasks.remove(task)
    return Response(status_code=204)


# ---------------------------------------------------------------------------
# ★ Extras (optional, all "make it yours" ideas from the brief)
# ---------------------------------------------------------------------------
@app.get("/stats", summary="Stats", description="Counts of total/done/open tasks.")
def stats():
    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    return {"total": total, "done": done, "open": total - done}


@app.post("/reset", summary="Reset", description="Restores the 3 example tasks. Handy for demos.")
def reset():
    global tasks, next_id
    tasks = [
        {"id": 1, "title": "Buy milk", "done": False},
        {"id": 2, "title": "Write README", "done": False},
        {"id": 3, "title": "Push to GitHub", "done": True},
    ]
    next_id = 4
    return {"status": "reset"}


# ---------------------------------------------------------------------------
# Pydantic validation errors -> clean 400 JSON (instead of FastAPI's default 422)
# This is what makes "empty title" return 400 with {"error": "..."} as the
# brief requires, rather than FastAPI's default 422 response.
# ---------------------------------------------------------------------------
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0]
    message = first_error.get("msg", "Invalid request body")
    return JSONResponse(status_code=400, content={"error": message})


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})
