import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser
from app.db.session import get_db
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service(db: Annotated[Session, Depends(get_db)]) -> TaskService:
    return TaskService(db)


Service = Annotated[TaskService, Depends(get_task_service)]


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, user: CurrentUser, service: Service) -> TaskRead:
    return TaskRead.model_validate(service.create(user.id, data))


@router.get("", response_model=list[TaskRead])
def list_tasks(user: CurrentUser, service: Service) -> list[TaskRead]:
    return [TaskRead.model_validate(t) for t in service.list(user.id)]


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: uuid.UUID, user: CurrentUser, service: Service) -> TaskRead:
    return TaskRead.model_validate(service.get(user.id, task_id))


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: uuid.UUID, data: TaskUpdate, user: CurrentUser, service: Service
) -> TaskRead:
    return TaskRead.model_validate(service.update(user.id, task_id, data))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: uuid.UUID, user: CurrentUser, service: Service) -> Response:
    service.delete(user.id, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
