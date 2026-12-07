import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.task import Task
from app.repositories.task import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.tasks = TaskRepository(db)

    def create(self, owner_id: uuid.UUID, data: TaskCreate) -> Task:
        task = Task(owner_id=owner_id, **data.model_dump())
        if task.status == "done":
            task.completed_at = datetime.now(UTC)
        self.tasks.add(task)
        return task

    def list(self, owner_id: uuid.UUID) -> Sequence[Task]:
        return self.tasks.list_owned(owner_id)

    def get(self, owner_id: uuid.UUID, task_id: uuid.UUID) -> Task:
        task = self.tasks.get_owned(task_id, owner_id)
        if task is None:
            raise NotFoundError("Task not found")
        return task

    def update(self, owner_id: uuid.UUID, task_id: uuid.UUID, data: TaskUpdate) -> Task:
        task = self.get(owner_id, task_id)
        old_status = task.status
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(task, field, value)
        if task.status != old_status:
            task.completed_at = datetime.now(UTC) if task.status == "done" else None
        self.db.flush()
        return task

    def delete(self, owner_id: uuid.UUID, task_id: uuid.UUID) -> None:
        task = self.get(owner_id, task_id)
        self.tasks.delete(task)
