# routers/legal_task_router.py
#
# 5 endpoints for the Legal Task Board.
# Follows your exact router pattern — single call to service per endpoint.
# Mount in main.py with prefix="/api/v1".

from uuid import UUID
from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.auth_service import get_current_user
from app.models.auth_model import User
from app.schemas.legal_task_schema import (
    LegalTaskCreate,
    LegalTaskPublic,
    LegalTaskUpdate,
    TaskBucketResponse,
)
from app.services.legal_task_service import LegalTaskService

task_router = APIRouter(prefix="/api/v1/tasks", tags=["Legal Tasks"])


# ══════════════════════════════════════════════════════════════
# POST /tasks/
# Create a task — manual OR auto-generated from hearing save
# ══════════════════════════════════════════════════════════════
@task_router.post(
    "/",
    response_model=LegalTaskPublic,
    status_code=201,
    summary="Create a new legal task linked to a case",
)
def create_task(
    payload: LegalTaskCreate = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Used both for:
      1. Manual task creation from the Add Task bottom sheet
      2. Auto-task creation from the Flutter hearing save hook
         (is_auto_generated=true, source_hearing_id set)

    Returns 409 if an auto-task for the same hearing already exists.
    """
    return LegalTaskService.create_task(
        db=db,
        payload=payload,
        user_id=current_user.id,
    )


# ══════════════════════════════════════════════════════════════
# GET /tasks/
# Bucketed board view — the main task board endpoint
# ══════════════════════════════════════════════════════════════
@task_router.get(
    "/",
    response_model=TaskBucketResponse,
    summary="Get all tasks bucketed into overdue / this week / upcoming / no date / completed",
)
def get_task_board(
    case_id: UUID | None = Query(
        default=None,
        description="Filter tasks for a specific case"
    ),
    utc_offset_hours: int = Query(
        default=5, ge=-12, le=14,
        description="Lawyer's UTC offset for bucket computation. Pakistan = 5"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Returns tasks in 5 buckets, sorted by priority within each bucket.
    Buckets computed using the lawyer's local timezone.
    Completed tasks from the last 30 days are included in the completed bucket.
    """
    return LegalTaskService.get_task_board(
        db=db,
        user_id=current_user.id,
        utc_offset_hours=utc_offset_hours,
        case_id=case_id,
    )


# ══════════════════════════════════════════════════════════════
# PATCH /tasks/{task_id}
# Update fields or toggle completion
# ══════════════════════════════════════════════════════════════
@task_router.patch(
    "/{task_id}",
    response_model=LegalTaskPublic,
    summary="Update task fields or mark as complete / incomplete",
)
def update_task(
    task_id: UUID,
    payload: LegalTaskUpdate = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Partial update — send only the fields that changed.
    Setting is_completed=true stamps completed_at.
    Setting is_completed=false clears completed_at (un-complete).
    """
    return LegalTaskService.update_task(
        db=db,
        task_id=task_id,
        payload=payload,
        user_id=current_user.id,
    )


# ══════════════════════════════════════════════════════════════
# DELETE /tasks/{task_id}
# Hard delete a task
# ══════════════════════════════════════════════════════════════
@task_router.delete(
    "/{task_id}",
    response_model=LegalTaskPublic,
    summary="Delete a task",
)
def delete_task(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return LegalTaskService.delete_task(
        db=db,
        task_id=task_id,
        user_id=current_user.id,
    )


# ══════════════════════════════════════════════════════════════
# Mount in main.py:
#
#   from app.routers.legal_task_router import router as task_router
#   app.include_router(task_router, prefix="/api/v1")
#
# Produces:
#   POST   /api/v1/tasks/
#   GET    /api/v1/tasks/
#   PATCH  /api/v1/tasks/{task_id}
#   DELETE /api/v1/tasks/{task_id}
# ══════════════════════════════════════════════════════════════