"""Точка входу FastAPI-застосунку TaskFlow API.

Реалізація відповідає контракту `docs/api/openapi.yaml` (ADR-0003, API-first).
Усі помилки повертаються в єдиному форматі `Error` — `{"code": "<HTTP>", "message": "..."}`.
"""
from fastapi import BackgroundTasks, FastAPI, Path, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from . import __version__, metrics, notifier, repository
from .db import init_db
from .models import Status, Task, TaskCreate, TaskUpdate

MAX_ID = 2**63 - 1  # верхня межа INTEGER у SQLite

app = FastAPI(title="TaskFlow API", version=__version__)
app.middleware("http")(metrics.metrics_middleware)
app.add_api_route("/metrics", metrics.metrics_endpoint, methods=["GET"], include_in_schema=False)


@app.on_event("startup")
def _startup() -> None:
    init_db()


def _error(status: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"code": str(status), "message": message})


@app.exception_handler(HTTPException)
async def _http_error(_: Request, exc: HTTPException) -> JSONResponse:
    """HTTP-помилки (404, 400, 405 ...) у форматі Error."""
    resp = _error(exc.status_code, str(exc.detail))
    if exc.headers:
        resp.headers.update(exc.headers)
    return resp


@app.exception_handler(RequestValidationError)
async def _validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Помилки валідації Pydantic → 422 у форматі Error."""
    first = exc.errors()[0] if exc.errors() else {}
    loc = ".".join(str(p) for p in first.get("loc", []))
    return _error(422, f"{loc}: {first.get('msg', 'invalid request')}")


@app.exception_handler(Exception)
async def _internal_error(_: Request, exc: Exception) -> JSONResponse:
    """Будь-яка неперехоплена помилка → 500 у форматі Error (без витоку деталей)."""
    return _error(500, "Internal server error")


TaskId = Path(ge=1, le=MAX_ID, description="Ідентифікатор задачі")


@app.get("/health")
def health() -> dict:
    """Перевірка живості: статус і версія застосунку."""
    return {"status": "ok", "version": __version__}


@app.get("/tasks", response_model=list[Task])
def list_tasks(status: Status | None = None):
    """Список задач з необов'язковим фільтром за статусом."""
    return repository.list_tasks(status.value if status else None)


@app.get("/tasks/stats")
def tasks_stats():
    """Агрегована статистика: загальна кількість і розподіл за статусами."""
    return repository.stats()


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(body: TaskCreate, background: BackgroundTasks):
    """Створити задачу; подія `task.created` надсилається у фоні після відповіді (CAPA INC-001, CA-1)."""
    due = body.due_date.isoformat() if body.due_date else None
    task = repository.create_task(body.title, body.description, body.priority, due)
    background.add_task(notifier.send, "task.created", task)
    return task


@app.get("/tasks/{task_id:int}", response_model=Task)
def get_task(task_id: int = TaskId):
    """Отримати задачу за ідентифікатором."""
    task = repository.get_task(task_id)
    if not task:
        raise HTTPException(404, f"Task {task_id} not found")
    return task


@app.patch("/tasks/{task_id:int}", response_model=Task)
def update_task(body: TaskUpdate, task_id: int = TaskId):
    """Часткове оновлення задачі."""
    if not repository.get_task(task_id):
        raise HTTPException(404, f"Task {task_id} not found")
    data = body.model_dump(exclude_unset=True)
    if data.get("status"):
        data["status"] = data["status"].value
    if data.get("due_date"):
        data["due_date"] = data["due_date"].isoformat()
    return repository.update_task(task_id, data)


@app.delete("/tasks/{task_id:int}", status_code=204)
def delete_task(task_id: int = TaskId):
    """Видалити задачу."""
    if not repository.delete_task(task_id):
        raise HTTPException(404, f"Task {task_id} not found")
    return Response(status_code=204)
