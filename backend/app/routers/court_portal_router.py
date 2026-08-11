# routers/court_portal_router.py
#
# 6 endpoints for the Court Portal feature.
# Follows your exact router pattern:
#   - Separate router (prefix="/court") — mount in main.py
#   - @router.get/post/patch/delete decorators
#   - Query/Path params with validation
#   - Depends(get_db) and Depends(get_current_user)
#   - Single call to CourtPortalService — no business logic here

from uuid import UUID
from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.auth_service import get_current_user
from app.models.auth_model import User
from app.schemas.court_portal_schema import (
    BenchRosterResponse,
    CertifiedCopyCreate,
    CertifiedCopyPublic,
    CertifiedCopyUpdate,
)
from app.services.court_portal_service import CourtPortalService

court_router = APIRouter(prefix="/api/v1/court", tags=["Court Portal"])


# ══════════════════════════════════════════════════════════════
# BENCH ROSTER
# ══════════════════════════════════════════════════════════════

@court_router.get(
    "/bench-roster",
    response_model=BenchRosterResponse,
    summary="Get bench roster — active cases grouped by court and judge",
)
def get_bench_roster(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Returns the lawyer's active cases grouped by (court_name, judge_name).
    Each bench card shows the judge, case count, and per-case stage + next hearing.
    Sorted by busiest court first.
    No external API — derived entirely from the lawyer's own case data.
    """
    return CourtPortalService.get_bench_roster(
        db=db,
        user_id=current_user.id,
    )


# ══════════════════════════════════════════════════════════════
# CERTIFIED COPIES
# ══════════════════════════════════════════════════════════════

@court_router.post(
    "/certified-copies",
    response_model=CertifiedCopyPublic,
    status_code=201,
    summary="Apply for a certified copy — starts at 'applied' status",
)
def create_certified_copy(
    payload: CertifiedCopyCreate = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return CourtPortalService.create_copy(
        db=db,
        payload=payload,
        user_id=current_user.id,
    )


@court_router.get(
    "/certified-copies",
    response_model=list[CertifiedCopyPublic],
    summary="List all certified copies, optionally filtered by status",
)
def list_certified_copies(
    status: str | None = Query(
        default=None,
        description="Filter by status: applied | processing | ready",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return CourtPortalService.get_all_copies(
        db=db,
        user_id=current_user.id,
        status_filter=status,
    )


@court_router.get(
    "/cases/{case_id}/certified-copies",
    response_model=list[CertifiedCopyPublic],
    summary="List all certified copies for a specific case",
)
def list_copies_by_case(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return CourtPortalService.get_copies_by_case(
        db=db,
        case_id=case_id,
        user_id=current_user.id,
    )


@court_router.patch(
    "/certified-copies/{copy_id}",
    response_model=CertifiedCopyPublic,
    summary="Advance status (applied→processing→ready) or correct fields",
)
def update_certified_copy(
    copy_id: UUID,
    payload: CertifiedCopyUpdate = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    State machine:  applied → processing → ready
    Backward transitions are rejected with 400.
    Only reference_number and description can be corrected at any stage.
    """
    return CourtPortalService.advance_status(
        db=db,
        copy_id=copy_id,
        payload=payload,
        user_id=current_user.id,
    )


@court_router.delete(
    "/certified-copies/{copy_id}",
    response_model=CertifiedCopyPublic,
    summary="Delete a certified copy application (only 'applied' status allowed)",
)
def delete_certified_copy(
    copy_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Only 'applied' copies can be deleted.
    Once processing begins, the record cannot be removed.
    Returns the deleted copy as confirmation.
    """
    return CourtPortalService.delete_copy(
        db=db,
        copy_id=copy_id,
        user_id=current_user.id,
    )


# ══════════════════════════════════════════════════════════════
# Mount in your main.py:
#
#   from app.routers.court_portal_router import router as court_router
#   app.include_router(court_router, prefix="/api/v1")
#
# This produces:
#   GET    /api/v1/court/bench-roster
#   POST   /api/v1/court/certified-copies
#   GET    /api/v1/court/certified-copies
#   GET    /api/v1/court/cases/{case_id}/certified-copies
#   PATCH  /api/v1/court/certified-copies/{copy_id}
#   DELETE /api/v1/court/certified-copies/{copy_id}
# ══════════════════════════════════════════════════════════════