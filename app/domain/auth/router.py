import logging

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.domain.users.models import User

from .schemas import LoginRequest, LoginResponse, TokenResponse, UserInfo
from .service import create_access_token, verify_password

router = APIRouter(tags=["auth"])
logger = logging.getLogger(__name__)


def _authenticate(username: str, password: str, db: Session) -> User | None:
    username = username.strip().lower()
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password):
        return None
    return user


@router.get("/")
def root():
    return {"message": "Welcome to Farm Scheduler API", "status": "active"}


@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = _authenticate(request.username, request.password, db)
    if not user:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"success": False, "message": "Invalid credentials"},
        )
    token = create_access_token(user.username)
    return LoginResponse(
        success=True,
        message="Login successful",
        access_token=token,
        token_type="bearer",
        user=UserInfo(
            id=user.id,
            username=user.username,
            name=user.name,
            role=user.role,
            avatar=user.avatar,
            assigned_checklists=[],
        ),
    )


@router.post("/token", response_model=TokenResponse)
def token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = _authenticate(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(user.username))
