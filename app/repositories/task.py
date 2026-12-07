import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task


class TaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, task: Task) -> Task:
        self.db.add(task)
        self.db.flush()
        return task

    def get_owned(self, task_id: uuid.UUID, owner_id: uuid.UUID) -> Task | None:
        stmt = select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        return self.db.scalar(stmt)

    def list_owned(self, owner_id: uuid.UUID) -> Sequence[Task]:
        stmt = (
            select(Task)
            .where(Task.owner_id == owner_id)
            .order_by(Task.created_at.desc(), Task.id)
            .limit(200)
        )
        return self.db.scalars(stmt).all()

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self.db.flush()
