from sqlalchemy.orm import Session
from fastapi import Depends, Body, APIRouter, Query
from uuid import UUID

from app.database.session import get_db
from app.services.auth_service import get_current_user


from app.services.hearing_service import HearingService




from app.schemas.hearing_schema import (
    TodayHearingResponse,
    HearingCreate,
    HearingPublic,
    HearingUpdate,
    CalendarMonthResponse,
    AdjournmentHistoryResponse
)
from app.models.auth_model import User

hearing_router= APIRouter(prefix= "/api/v1/hearings", tags=["Hearings"])

# ---------------------------------------------------
# 🔹 Case Hearings Routers 
# ---------------------------------------------------


@hearing_router.get(
    "/today",
    response_model=list[TodayHearingResponse],
    summary="Get all hearings scheduled for today with case context",
)
def get_today_hearings(
    utc_offset_hours: int = Query(default= 5, ge=-12, le=14),
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.get_today_hearings(
        db=db, 
        utc_offset_hours=utc_offset_hours, 
        user_id=current_user.id)


@hearing_router.get(
    "/upcoming-deadlines",
    response_model=list[TodayHearingResponse],
    summary="Get hearings within next N days for deadline cards",
)
def get_upcoming_hearing(
    days_ahead: int = Query(default=7, ge=1, le=30),
    utc_offset_hours: int = Query(default=5, ge=-12, le=14),
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.get_upcoming_deadlines(
        db=db,
        days_ahead=days_ahead,
        utc_offset_hours=utc_offset_hours,
        user_id=current_user.id
    )






# ──────────────────────────────────────────────────────────────
# GET /hearings/calendar
# Returns all hearing days for a month — grouped, with conflict flags
#
# IMPORTANT: This route MUST be registered BEFORE /{case_id}/hearings
# in your router to avoid FastAPI treating "calendar" as a case_id UUID.
# Add it at the top of the hearing routes block.
# ──────────────────────────────────────────────────────────────
@hearing_router.get(
    "/calendar",
    response_model=CalendarMonthResponse,
    summary="Get all hearings for a month, grouped by date with conflict detection",
)
def get_calendar_month(
    year: int = Query(..., ge=2000, le=2100, description="Calendar year e.g. 2026"),
    month: int = Query(..., ge=1, le=12, description="Calendar month 1–12"),
    utc_offset_hours: int = Query(
        default=5, ge=-12, le=14,
        description="Lawyer's UTC offset. Pakistan = 5"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return HearingService.get_calendar_month(
        db=db,
        year=year,
        month=month,
        utc_offset_hours=utc_offset_hours,
        user_id=current_user.id,
    )
 
 
# ──────────────────────────────────────────────────────────────
# GET /cases/{case_id}/hearings/adjournments
# Returns adjournment history for a specific case
#
# NOTE: Register this BEFORE /{case_id}/hearings/{hearing_id}
# to avoid "adjournments" being matched as a hearing_id UUID.
# ──────────────────────────────────────────────────────────────
@hearing_router.get(
    "/{case_id}/adjournments",
    response_model=AdjournmentHistoryResponse,
    summary="Get full adjournment history for a case",
)
def get_adjournment_history(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.get_adjournment_history(
        db=db,
        case_id=case_id,
        user_id=current_user.id
    )
# -------------------------------------------------------------------
# 🔹 Group B: Specific Hearing Operations (by hearing_id UUID)
# -------------------------------------------------------------------

@hearing_router.get(
    "/{hearing_id}", 
    response_model=HearingPublic, 
    summary="Get hearing by ID"
)
def get_hearing(
    hearing_id: UUID,
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.get_hearing(db, hearing_id, current_user.id)


@hearing_router.patch(
    "/{hearing_id}", 
    response_model=HearingPublic, 
    summary="Update a hearing"
)
def update_hearing(
    hearing_id: UUID,
    payload: HearingUpdate = Body(...),
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.update_hearing(db, hearing_id, payload, current_user.id)


@hearing_router.delete(
    "/{hearing_id}", 
    response_model=HearingPublic, 
    summary="Delete a hearing"
)
def delete_hearing(
    hearing_id: UUID,
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.delete_hearing(db, hearing_id, current_user.id)

# -------------------------------------------------------------------
# 🔹 Group C: Case-Context Endpoints 
# -------------------------------------------------------------------

@hearing_router.post(
    "/case/{case_id}", 
    response_model=HearingPublic, 
    summary="Add a hearing to a case"
)
def create_hearing(
    case_id: UUID,
    payload: HearingCreate = Body(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return HearingService.create_hearing(db, case_id, payload, current_user.id)


@hearing_router.get(
    "/case/{case_id}", 
    response_model=list[HearingPublic], 
    summary="List all hearings for a case"
)
def list_case_hearings(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return HearingService.get_hearings_by_case(db, case_id, current_user.id)


#this is the testing endpoint 
# @router.post("/_test/create-hearing")
# def create_test_hearing_endpoint(db: Session = Depends(get_db)):
#     hearing = Hearing(
#         title="Notification Test Hearing",
#         notes="Scheduler test",
#         hearing_datetime=datetime.now(timezone.utc) + timedelta(minutes=122),
#         user_id="691b5d71-4c61-498b-a9e3-865bd55ce00c",
#         case_id="45358e6b-c3f4-412e-86b7-6dae8535a18c",
#     )

#     db.add(hearing)
#     db.commit()

#     return {"status": "created", "time": hearing.hearing_datetime}






























