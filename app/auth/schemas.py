import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.auth.roles import Role


class UserCreate(BaseModel):
    """Payload an admin uses to create a member inside their own organization."""

    email: EmailStr
    password: str
    full_name: str | None = None
    role: Role = Role.USER  # admins may create USER (or another ADMIN) in their org


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str | None
    role: Role
    organization_id: uuid.UUID | None
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
