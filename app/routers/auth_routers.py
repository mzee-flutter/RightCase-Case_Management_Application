from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends, HTTPException,status
from app.database.session import get_db
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.schemas.auth_schema import AuthResponse, TokenResponse
from app.schemas import auth_schema 
from app.schemas.auth_schema import FCMTokenRequest
from app.models.auth_model import User
from app.services import auth_service
from app.services.auth_service import (
    register_user,
    login_user,
    get_current_user,
    generate_tokens,
    refresh_access_token,
    revoke_refresh,
    save_user_fcm_token
     
)
from app.services.notification_services import send_hearing_notification    


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(user: auth_schema.UserCreate, db: Session = Depends(get_db)) -> AuthResponse:
    return auth_service.register_user(db=db, user=user)


@router.post("/login", response_model=AuthResponse)
def login(user: auth_schema.UserLogin, db: Session = Depends(get_db))-> AuthResponse:
    return auth_service.login_user(db=db, user=user)


# This Route use the Data_form to use it for the authorization in swagger UI.
# @router.post("/login", response_model=TokenResponse)
# def login(form_data:OAuth2PasswordRequestForm= Depends(), db: Session=Depends(get_db))->TokenResponse:
#     user_schema = auth_schema.UserLogin(email=form_data.username, password=form_data.password)
#     return auth_service.login_user(db=db, user=user_schema)
    

@router.post("/refresh", response_model=auth_schema.TokenResponse)
def refresh(body:auth_schema.TokenRefresh, db:Session= Depends(get_db)):
    return auth_service.refresh_access_token(db, body.refresh_token)

@router.delete("/logout")
def logout(body:auth_schema.TokenRefresh, db:Session= Depends(get_db)):
    return auth_service.revoke_refresh(db=db, raw_refresh= body.refresh_token)


@router.get("/me", response_model=auth_schema.UserPublic)
def get_me(current_user:User= Depends(get_current_user)):
    return current_user

@router.post("/fcm-token", summary="Save user FCM token")
def save_fcm_token(
    payload: FCMTokenRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return save_user_fcm_token(
        db=db,
        user_id=current_user.id,
        fcm_token=payload.fcm_token,
    )


@router.post("/push")
def test_push(token: str):
    send_hearing_notification(
        token=token,
        title="Test Hearing",
        body="Hello from backend 🚀",
        data={"hearing_id": "123"}
    )
    return {"message": "sent"}


# ---- Forgot password / reset / change password ----

@router.post("/forgot-password", response_model=auth_schema.MessageResponse)
def forgot_password(payload: auth_schema.ForgotPasswordRequest, db: Session = Depends(get_db)):
    return auth_service.forgot_password(db, payload)


@router.post("/verify-otp", response_model=auth_schema.VerifyOtpResponse)
def verify_otp(payload: auth_schema.VerifyOtpRequest, db: Session = Depends(get_db)):
    return auth_service.verify_otp(db, payload)


@router.post("/reset-password", response_model=auth_schema.MessageResponse)
def reset_password(payload: auth_schema.ResetPasswordRequest, db: Session = Depends(get_db)):
    return auth_service.reset_password(db, payload)


@router.patch("/change-password", response_model=auth_schema.ChangePasswordResponse)
def change_password(
    payload: auth_schema.ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return auth_service.change_password(db, current_user, payload)


@router.delete("/delete-account", response_model=auth_schema.MessageResponse)
def delete_account(
    payload: auth_schema.DeleteAccountRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return auth_service.delete_account(db, current_user, payload)