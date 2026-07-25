from datetime import datetime, timezone
from threading import Lock
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query, Response, status
from pydantic import BaseModel, Field, StringConstraints


TaskTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
TaskId = Annotated[int, Path(gt=0, description="The unique task identifier")]


class TaskCreate(BaseModel):
    title: TaskTitle
    description: str | None = None
    completed: bool = False


class TaskReplace(BaseModel):
    title: TaskTitle
    description: str | None = None
    completed: bool


class TaskCompletionUpdate(BaseModel):
    completed: bool


class Task(BaseModel):
    id: int = Field(gt=0)
    title: str
    description: str | None
    completed: bool
    created_at: datetime


app = FastAPI(
    title="Daily To-Do List API",
    description="A small in-memory API for managing daily tasks.",
    version="1.0.0",
)

_tasks: dict[int, Task] = {}
_tasks_lock = Lock()
_next_task_id = 1


def _task_not_found(task_id: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found",
    )


@app.get("/", summary="Welcome to the API")
def read_root() -> dict[str, str]:
    return {"message": "Welcome to the Daily To-Do List API"}


@app.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
)
def create_task(task: TaskCreate) -> Task:
    global _next_task_id

    with _tasks_lock:
        task_id = _next_task_id
        _next_task_id += 1
        created_task = Task(
            id=task_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=datetime.now(timezone.utc),
        )
        _tasks[task_id] = created_task

    return created_task


@app.get("/tasks", response_model=list[Task], summary="List tasks")
def list_tasks(
    completed: bool | None = Query(
        default=None,
        description="Filter tasks by completion status",
    ),
) -> list[Task]:
    with _tasks_lock:
        tasks = sorted(_tasks.values(), key=lambda task: task.id)

    if completed is None:
        return tasks
    return [task for task in tasks if task.completed is completed]


@app.get("/tasks/{task_id}", response_model=Task, summary="Get a task")
def get_task(task_id: TaskId) -> Task:
    with _tasks_lock:
        task = _tasks.get(task_id)

    if task is None:
        raise _task_not_found(task_id)
    return task


@app.put("/tasks/{task_id}", response_model=Task, summary="Replace a task")
def replace_task(task_id: TaskId, replacement: TaskReplace) -> Task:
    with _tasks_lock:
        existing_task = _tasks.get(task_id)
        if existing_task is None:
            raise _task_not_found(task_id)

        updated_task = Task(
            id=existing_task.id,
            title=replacement.title,
            description=replacement.description,
            completed=replacement.completed,
            created_at=existing_task.created_at,
        )
        _tasks[task_id] = updated_task

    return updated_task


@app.patch(
    "/tasks/{task_id}/completion",
    response_model=Task,
    summary="Update a task's completion status",
)
def update_task_completion(
    task_id: TaskId,
    update: TaskCompletionUpdate,
) -> Task:
    with _tasks_lock:
        existing_task = _tasks.get(task_id)
        if existing_task is None:
            raise _task_not_found(task_id)

        updated_task = Task(
            id=existing_task.id,
            title=existing_task.title,
            description=existing_task.description,
            completed=update.completed,
            created_at=existing_task.created_at,
        )
        _tasks[task_id] = updated_task

    return updated_task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(task_id: TaskId) -> Response:
    with _tasks_lock:
        if task_id not in _tasks:
            raise _task_not_found(task_id)
        del _tasks[task_id]

    return Response(status_code=status.HTTP_204_NO_CONTENT)
