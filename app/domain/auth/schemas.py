from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserInfo(BaseModel):
    id: str
    username: str
    name: str | None
    role: str
    avatar: str | None
    assigned_checklists: list = []


class LoginResponse(BaseModel):
    success: bool
    message: str
    access_token: str | None = None
    token_type: str | None = None
    user: UserInfo | None = None
