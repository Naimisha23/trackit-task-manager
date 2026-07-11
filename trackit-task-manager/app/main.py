from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import auth_router, projects_router, tasks_router, audit_router

# Create tables on startup (fine for SQLite demo; use Alembic migrations for real prod MySQL)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TrackIt API",
    description="A role-based task management REST API with JWT auth, nested task hierarchies, and audit logging.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(projects_router.router)
app.include_router(tasks_router.router)
app.include_router(audit_router.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "TrackIt API is running. Visit /docs for API documentation."}
