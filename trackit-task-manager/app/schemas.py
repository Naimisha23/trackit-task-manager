import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict
from app.models import RoleEnum, StatusEnum


# ---------- User ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: RoleEnum = RoleEnum.member


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    role: RoleEnum
    created_at: datetime.datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Project ----------
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str]
    owner_id: int
    created_at: datetime.datetime


# ---------- Subtask ----------
class SubtaskCreate(BaseModel):
    title: str


class SubtaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    is_done: int
    task_id: int


# ---------- Task ----------
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime.datetime] = None
    assignee_id: Optional[int] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[StatusEnum] = None
    due_date: Optional[datetime.datetime] = None
    assignee_id: Optional[int] = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: Optional[str]
    status: StatusEnum
    due_date: Optional[datetime.datetime]
    project_id: int
    assignee_id: Optional[int]
    created_at: datetime.datetime
    subtasks: List[SubtaskOut] = []


# ---------- Audit Log ----------
class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    entity_type: str
    entity_id: int
    action: str
    detail: Optional[str]
    performed_by: int
    timestamp: datetime.datetime


# ---------- Paginated response ----------
class PaginatedTasks(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[TaskOut]
