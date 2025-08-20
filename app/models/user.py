from pydantic import BaseModel
from enum import Enum
from uuid import UUID
from datetime import datetime

class Role(str, Enum):
    USER = "USER"
    MANAGER = "MANAGER"
    ADMIN = "ADMIN"

class UserBase(BaseModel):
    username: str
    role: Role
    department_id: UUID | None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        orm_mode = True