from fastapi import APIRouter, Depends, Query, UploadFile, File, Form, Body
from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import Request

from app.database.session import get_db
from app.schemas.case_schema import (
    CaseCreate, CaseUpdate, CasePublic,
    CourtCategoryPublic, CaseTypePublic,
    CaseStagePublic, CaseStatusPublic,
    CaseFilePublic, CaseRelatedClientPublic,
    CaseRelatedClientBatchCreate
)
from app.services.case_service import (
    CaseService, CourtCategoryService,
    CaseTypeService, CaseStageService,
    CaseStatusService, CaseFileService,
    CaseRelatedClientService,
    
)
from app.services.hearing_service import HearingService
from app.services.auth_service import get_current_user
from app.models.auth_model import User

router = APIRouter(prefix="/api/v1/cases", tags=["Cases"])

# ---------------------------------------------------
# 🔹 CASES ROUTES
# ---------------------------------------------------

@router.post("/", response_model=CasePublic)
def create_case(
    case_in: CaseCreate,
      db: Session = Depends(get_db),
      current_user: User= Depends(get_current_user)
    ):
    return CaseService.create_case(db, case_in, current_user.id)


@router.get("/", response_model=list[CasePublic])
def list_cases(
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sort: str | None = Query(None),
    db: Session = Depends(get_db),
    request: Request = None,
    current_user: User= Depends(get_current_user)
):
    return CaseService.search_cases(db, request, current_user.id, q, page, size, sort)


@router.get("/archived", response_model=list[CasePublic])
def list_archived_cases(
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sort: str | None = Query(None),
    db: Session = Depends(get_db),
    request: Request = None,
    current_user: User= Depends(get_current_user)
):
    return CaseService.search_archived_cases(
        db, 
        request,
        current_user.id,
        q=q, 
        page=page, 
        size=size, 
        sort=sort
        )


# ---------------------------------------------------
# 🔹 COURT CATEGORY ROUTES
# ---------------------------------------------------

@router.get("/categories", response_model=list[CourtCategoryPublic])
def get_all_categories(db: Session = Depends(get_db)):
    return CourtCategoryService.get_all_categories(db)


@router.get("/categories/{category_id}", response_model=CourtCategoryPublic)
def get_category_by_id(category_id: UUID, db: Session = Depends(get_db)):
    return CourtCategoryService.get_category_by_id(db, category_id)


@router.get("/categories/{category_id}/subcategories", response_model=list[CourtCategoryPublic])
def get_subcategories(category_id: UUID, db: Session = Depends(get_db)):
    return CourtCategoryService.get_subcategories(db, category_id)


# ---------------------------------------------------
# 🔹 CASE TYPE / STAGE / STATUS ROUTES
# ---------------------------------------------------

@router.get("/types", response_model=list[CaseTypePublic])
def get_all_case_types(db: Session = Depends(get_db)):
    return CaseTypeService.get_all_case_types(db)


@router.get("/types/{case_type_id}", response_model=CaseTypePublic)
def get_case_type_by_id(case_type_id: UUID, db: Session = Depends(get_db)):
    return CaseTypeService.get_case_type_by_id(db, case_type_id)


@router.get("/stages", response_model=list[CaseStagePublic])
def get_all_case_stages(db: Session = Depends(get_db)):
    return CaseStageService.get_all_case_stages(db)


@router.get("/stages/{stage_id}", response_model=CaseStagePublic)
def get_case_stage_by_id(stage_id: UUID, db: Session = Depends(get_db)):
    return CaseStageService.get_case_stage_by_id(db, stage_id)


@router.get("/statuses", response_model=list[CaseStatusPublic])
def get_all_case_statuses(db: Session = Depends(get_db)):
    return CaseStatusService.get_all_case_statuses(db)


@router.get("/statuses/{status_id}", response_model=CaseStatusPublic)
def get_case_status_by_id(status_id: UUID, db: Session = Depends(get_db)):
    return CaseStatusService.get_case_status_by_id(db, status_id)


# ---------------------------------------------------
# 🔹 CASE FILE ROUTES
# ---------------------------------------------------


@router.post("/{case_id}/files", response_model=list[CaseFilePublic])
async def upload_case_files(
    case_id: UUID,
      request: Request,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    """
    Upload one or multiple files in same endpoint.
    Frontend will send either one file field or multiple 'files' fields.
    """
    # CaseFileService.create_many_files expects list[UploadFile]
    return CaseFileService.create_many_files(db, case_id, files, request, current_user.id)



@router.get("/{case_id}/files", response_model=list[CaseFilePublic])
def get_case_files(
    case_id: UUID, 
    db: Session = Depends(get_db), 
    request: Request = None,
    current_user: User= Depends(get_current_user)
):
    return CaseFileService.get_all_files_by_case(db, case_id, request, current_user.id)


@router.get("/files/{file_id}", response_model=CaseFilePublic)
def get_case_file(
    file_id: UUID, 
    db: Session = Depends(get_db), 
    request: Request = None,
    current_user: User= Depends(get_current_user)
):
    return CaseFileService.get_case_file_by_id(db, file_id, request, current_user.id)


@router.delete("/files/{file_id}", response_model=CaseFilePublic)
def delete_case_file(
    file_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseFileService.delete_case_file(db, file_id, current_user.id)


# ---------------------------------------------------
# 🔹 CASE MANAGEMENT ROUTES
# ---------------------------------------------------

@router.get("/{case_id}", response_model=CasePublic, summary="Get Single Case By ID")
def get_case(
    case_id: UUID, 
    db: Session = Depends(get_db), 
    request: Request = None,
    current_user: User= Depends(get_current_user)
):
    return CaseService.get_case(db, case_id, current_user.id, request)


@router.patch("/{case_id}", response_model=CasePublic)
def update_case(
    case_id: UUID, 
    case_in: CaseUpdate, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseService.update_case(db, case_id, case_in, current_user.id)


@router.delete("/{case_id}", response_model=CasePublic)
def archive_case(
    case_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseService.archive_case(db, case_id, current_user.id)


@router.put("/{case_id}/restore", response_model=CasePublic)
def restore_case(
    case_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseService.restore_case(db, case_id, current_user.id)


@router.delete("/{case_id}/permanent", response_model=CasePublic)
def delete_case_permanently(
    case_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseService.delete_case_permanently(db, case_id, current_user.id)


# ---------------------------------------------------
# 🔹 RELATED CLIENT ROUTES (Clean & Correct)
# ---------------------------------------------------

# Batch add many related clients
@router.post(
    "/{case_id}/related-clients",
    response_model=list[CaseRelatedClientPublic],
    summary="Attach one or many related clients to a case"
)
def add_related_clients_batch(
    case_id: UUID,
    payload: CaseRelatedClientBatchCreate = Body(...),
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseRelatedClientService.add_many_related_clients(db, case_id, payload, current_user.id)


@router.get("/{case_id}/related-clients", response_model=list[CaseRelatedClientPublic])
def list_related_clients(
    case_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseRelatedClientService.get_all_related_clients(db, case_id, current_user.id)


@router.get("/related-clients/{related_id}", response_model=CaseRelatedClientPublic)
def get_related_client(
    related_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseRelatedClientService.get_related_client(db, related_id, current_user.id)


@router.put("/related-clients/{related_id}", response_model=CaseRelatedClientPublic)
def update_related_client(
    related_id: UUID, 
    role: str | None = None, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseRelatedClientService.update_related_client(db, related_id, role, current_user.id)


@router.delete("/related-clients/{related_id}", response_model=CaseRelatedClientPublic)
def delete_related_client(
    related_id: UUID, 
    db: Session = Depends(get_db),
    current_user: User= Depends(get_current_user)
):
    return CaseRelatedClientService.delete_related_client(db, related_id, current_user.id)


