# Daily To-Do List API

A basic FastAPI application for managing a daily to-do list. Tasks are stored
in memory, so they are cleared whenever the server restarts.

## Requirements

- Python 3.10 or newer
- `pip`

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the API

```bash
python -m uvicorn main:app --reload
```

The API is available at <http://127.0.0.1:8000>. Open the interactive Swagger
documentation at <http://127.0.0.1:8000/docs>.

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Return a welcome message |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks` | List tasks |
| `GET` | `/tasks?completed=true` | Filter tasks by completion status |
| `GET` | `/tasks/{task_id}` | Get one task |
| `PUT` | `/tasks/{task_id}` | Replace a task's editable fields |
| `PATCH` | `/tasks/{task_id}/completion` | Change a task's completion status |
| `DELETE` | `/tasks/{task_id}` | Delete a task |

Create a task:

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Review FastAPI","description":"Try the Swagger docs"}'
```

Example response:

```json
{
  "id": 1,
  "title": "Review FastAPI",
  "description": "Try the Swagger docs",
  "completed": false,
  "created_at": "2026-07-26T00:00:00Z"
}
```

Mark the task complete:

```bash
curl -X PATCH http://127.0.0.1:8000/tasks/1/completion \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'
```

`PUT /tasks/{task_id}` replaces all editable fields and therefore requires
`title` and `completed`. The optional `description` defaults to `null`.

Unknown task IDs return `404 Not Found`. Invalid request bodies and non-positive
task IDs return FastAPI's standard `422 Unprocessable Entity` response.
