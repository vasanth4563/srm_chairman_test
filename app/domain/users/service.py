import uuid

from sqlalchemy.orm import Session

from app.domain.auth.service import get_password_hash

from .models import User
from .schemas import CreateUserRequest


def get_all_users(db: Session) -> list[User]:
    return db.query(User).all()


def create_user(db: Session, data: CreateUserRequest) -> User | None:
    username = data.username.strip().lower()
    if db.query(User).filter(User.username == username).first():
        return None
    user = User(
        id=str(uuid.uuid4()),
        username=username,
        password=get_password_hash(data.password),
        name=data.name,
        role=data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
