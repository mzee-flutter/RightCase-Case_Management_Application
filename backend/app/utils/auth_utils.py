from passlib.context import CryptContext
import secrets, hashlib
from jose import JWTError, jwt
from datetime import datetime, timedelta, UTC
from dotenv import load_dotenv
import os


load_dotenv()



pwd_context= CryptContext(schemes=["bcrypt"], deprecated= "auto")



def hash_password(password:str)->str:
    return pwd_context.hash(password)


def verify_password(plain_password:str, hash_password:str)->bool:
    return pwd_context.verify(plain_password, hash_password)
    



def _sha256(input: str):
    return hashlib.sha256(input.encode()).hexdigest()



def create_access_token(data:dict):
    to_encode= data.copy()
    expire_in= datetime.now(UTC) +timedelta(minutes= int(os.getenv("ACCESS_TOKEN_EXPIRY_MIN")))
    to_encode.update({"exp":expire_in, "type": "access"})

    access_token= jwt.encode(to_encode, os.getenv("JWT_SECRET_KEY"), algorithm=os.getenv("ALGORITHM"))
    return access_token, expire_in




def create_refresh_token():
    raw_refresh= secrets.token_urlsafe(64)
    return raw_refresh, _sha256(raw_refresh)


def decode_accesss_token(token:str):
    try:
        payload= jwt.decode(token, os.getenv("JWT_SECRET_KEY"), os.getenv("ALGORITHM"))
        return payload
    except JWTError as e:
        print("JWT decode error: ", e )
        return None


# ---- Password reset ----

def generate_otp() -> str:
    """Cryptographically secure 6-digit OTP. Never use `random` for this."""
    return f"{secrets.randbelow(1_000_000):06d}"


def create_password_reset_token(user_id) -> tuple[str, datetime]:
    """
    Short-lived, purpose-scoped JWT issued only after OTP verification.
    Carries type="password_reset" so it can never be accepted by
    get_current_user as a regular access token, even if leaked.
    """
    expire_in = datetime.now(UTC) + timedelta(minutes=int(os.getenv("RESET_TOKEN_EXPIRY_MIN", 10)))
    payload = {"sub": str(user_id), "type": "password_reset", "exp": expire_in}

    token = jwt.encode(payload, os.getenv("JWT_SECRET_KEY"), algorithm=os.getenv("ALGORITHM"))
    return token, expire_in


def decode_password_reset_token(token: str):
    try:
        payload = jwt.decode(token, os.getenv("JWT_SECRET_KEY"), os.getenv("ALGORITHM"))
    except JWTError as e:
        print("JWT decode error: ", e)
        return None

    if payload.get("type") != "password_reset":
        return None
    return payload