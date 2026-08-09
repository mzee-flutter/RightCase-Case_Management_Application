from fastapi import APIRouter, Depends, UploadFile, File, Request
from sqlalchemy.orm import Session
from uuid import UUID

from app.database.session import get_db
from app.services.auth_service import get_current_user
from app.models.auth_model import User

from app.services.scan_service import ScanService
from app.schemas.scan_schema import ScanExtractionResponse, ScanConfirmRequest, ScanPublic
from app.schemas.hearing_schema import HearingPublic

scan_router = APIRouter(prefix="/api/v1/scan", tags=["Document Scan"])


@scan_router.post(
    "/extract",
    response_model=ScanExtractionResponse,
    summary="Upload a photo of a court document and extract hearing fields",
)
async def extract_from_scan(
    request: Request,
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await ScanService.extract_from_image(db, image, request, current_user.id)


@scan_router.post(
    "/{scan_id}/confirm",
    response_model=HearingPublic,
    summary="Confirm a scanned document's fields and create the hearing",
)
def confirm_scan(
    scan_id: UUID,
    payload: ScanConfirmRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ScanService.confirm_scan(db, scan_id, payload, current_user.id)


@scan_router.post(
    "/{scan_id}/discard",
    response_model=ScanPublic,
    summary="Discard a scanned document without creating a hearing",
)
def discard_scan(
    scan_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ScanService.discard_scan(db, scan_id, current_user.id)