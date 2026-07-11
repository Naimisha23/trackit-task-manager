# TrackIt — Role-Based Task Management API

A backend REST API for managing projects, tasks, and subtasks with role-based access control (Admin / Manager / Member). Built to demonstrate practical backend engineering: authentication, authorization, relational data modeling, and observability — not just CRUD.

## Features
- **JWT-based authentication** — signup/login with hashed passwords (bcrypt)
- **Role-based access control (RBAC)** — Admin, Manager, Member permissions enforced at the endpoint level
- **Nested data model** — Projects → Tasks → Subtasks with proper foreign key relationships
- **Search, filter & pagination** — filter tasks by status, assignee, or free-text search, with page-based results
- **Audit logging** — every task creation, update, and deletion is recorded with who did what and when
- **Auto-generated API docs** — interactive Swagger UI via FastAPI

## Tech Stack
**FastAPI** · **SQLAlchemy** · **SQLite/MySQL** · **JWT (python-jose)** · **Pydantic v2** · **Passlib/bcrypt**

## Project Structure
```
trackit-task-manager/
├── app/
│   ├── main.py            # FastAPI app entrypoint
│   ├── models.py          # SQLAlchemy ORM models
│   ├── schemas.py         # Pydantic request/response schemas
│   ├── auth.py             # JWT creation/validation, password hashing, RBAC dependency
│   ├── database.py         # DB engine/session setup
│   └── routers/
│       ├── auth_router.py       # /auth/signup, /auth/login
│       ├── projects_router.py   # /projects CRUD
│       ├── tasks_router.py      # /tasks CRUD, subtasks, filtering
│       └── audit_router.py      # /audit-logs
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

```bash
git clone https://github.com/Naimisha23/trackit-task-manager.git
cd trackit-task-manager

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env            # then edit .env if needed (defaults work out of the box with SQLite)

uvicorn app.main:app --reload
```

Visit **http://127.0.0.1:8000/docs** for the interactive Swagger UI — you can try every endpoint from the browser.

## Quick Usage Walkthrough

1. **Sign up:** `POST /auth/signup` with `{"name", "email", "password", "role"}` (role: `admin` / `manager` / `member`)
2. **Log in:** `POST /auth/login` (form data: `username`=email, `password`) → returns a JWT `access_token`
3. **Authenticate:** send `Authorization: Bearer <token>` on all further requests
4. **Create a project:** `POST /projects/` (admin/manager only)
5. **Create tasks:** `POST /tasks/?project_id=<id>`
6. **Filter/search tasks:** `GET /tasks/?project_id=<id>&status=in_progress&search=homepage&page=1&page_size=10`
7. **Check the audit trail:** `GET /audit-logs/` (admin/manager only)

## Switching to MySQL for Production

The app uses SQLAlchemy, so swapping databases only means changing one environment variable:

```
DATABASE_URL=mysql+pymysql://user:password@host:3306/trackit
```

(Add `pymysql` to `requirements.txt` when doing this.)

## Deployment
Deployed for free on **Render** — connect this repo, set the start command to:
```
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```
and add the same environment variables from `.env.example`.

**Live demo:** _[add your deployed link here once live]_

## Possible Future Improvements
- Alembic migrations for schema versioning
- Rate limiting on auth endpoints
- Email verification on signup
- WebSocket-based real-time task updates
