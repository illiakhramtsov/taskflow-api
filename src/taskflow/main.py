"""Точка входу FastAPI-застосунку TaskFlow API."""
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse

from . import __version__, notifier, repository
from .db import init_db
from .models import Status, Task, TaskCreate, TaskUpdate

app = FastAPI(title="TaskFlow API", version=__version__)


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.exception_handler(HTTPException)
async def _http_error(_, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code,
                        content={"code": str(exc.status_code), "message": exc.detail})


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.get("/tasks", response_model=list[Task])
def list_tasks(status: Status | None = None):
    return repository.list_tasks(status.value if status else None)


@app.get("/tasks/stats")
def tasks_stats():
    return repository.stats()


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(body: TaskCreate):
    task = repository.create_task(body.title, body.description, body.priority)
    notifier.send("task.created", task)
    return task


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    task = repository.get_task(task_id)
    if not task:
        raise HTTPException(404, f"Task {task_id} not found")
    return task


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, body: TaskUpdate):
    if not repository.get_task(task_id):
        raise HTTPException(404, f"Task {task_id} not found")
    data = body.model_dump()
    if data.get("status"):
        data["status"] = data["status"].value
    return repository.update_task(task_id, data)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if not repository.delete_task(task_id):
        raise HTTPException(404, f"Task {task_id} not found")
    return Response(status_code=204)
