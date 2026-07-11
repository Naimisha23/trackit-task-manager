from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def log_action(db: Session, entity_type: str, entity_id: int, action: str, detail: str, user_id: int):
    entry = models.AuditLog(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        detail=detail,
        performed_by=user_id,
    )
    db.add(entry)
    db.commit()


@router.post("/", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    project_id: int,
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    task = models.Task(
        title=task_in.title,
        description=task_in.description,
        due_date=task_in.due_date,
        assignee_id=task_in.assignee_id,
        project_id=project_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    log_action(db, "Task", task.id, "created", f"Task '{task.title}' created", current_user.id)
    return task


@router.get("/", response_model=schemas.PaginatedTasks)
def list_tasks(
    project_id: Optional[int] = None,
    status_filter: Optional[models.StatusEnum] = Query(None, alias="status"),
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = db.query(models.Task)

    if project_id:
        query = query.filter(models.Task.project_id == project_id)
    if status_filter:
        query = query.filter(models.Task.status == status_filter)
    if assignee_id:
        query = query.filter(models.Task.assignee_id == assignee_id)
    if search:
        like = f"%{search}%"
        query = query.filter(or_(models.Task.title.ilike(like), models.Task.description.ilike(like)))

    total = query.count()
    results = query.offset((page - 1) * page_size).limit(page_size).all()

    return schemas.PaginatedTasks(total=total, page=page, page_size=page_size, results=results)


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=schemas.TaskOut)
def update_task(
    task_id: int,
    task_update: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    changes = []
    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        old_value = getattr(task, field)
        if old_value != value:
            changes.append(f"{field}: {old_value} -> {value}")
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    if changes:
        log_action(db, "Task", task.id, "updated", "; ".join(changes), current_user.id)

    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    log_action(db, "Task", task_id, "deleted", f"Task '{task.title}' deleted", current_user.id)
    return None


@router.post("/{task_id}/subtasks", response_model=schemas.SubtaskOut, status_code=status.HTTP_201_CREATED)
def add_subtask(
    task_id: int,
    subtask_in: schemas.SubtaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    subtask = models.Subtask(title=subtask_in.title, task_id=task_id)
    db.add(subtask)
    db.commit()
    db.refresh(subtask)
    return subtask
