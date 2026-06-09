import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class OrganizationCreate(BaseModel):
    """Superadmin payload: create a tenant and its first admin in one call."""

    name: str
    slug: str | None = None  # auto-derived from name when omitted

    admin_email: EmailStr
    admin_password: str
    admin_full_name: str | None = None


class OrganizationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime
