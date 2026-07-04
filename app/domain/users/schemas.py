from pydantic import BaseModel


class UserOut(BaseModel):
    id: str
    username: str
    name: str | None
    role: str
    avatar: str | None

    model_config = {"from_attributes": True}


class CreateUserRequest(BaseModel):
    username: str
    password: str
    name: str | None = None
    role: str = "employee"
