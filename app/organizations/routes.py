from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import service as auth_service
from app.auth.dependencies import require_role
from app.auth.models import User
from app.auth.roles import Role
from app.organizations import service
from app.organizations.schemas import OrganizationCreate, OrganizationRead
from app.core.database import get_db

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post("", response_model=OrganizationRead, status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role(Role.SUPERADMIN)),
):
    """Superadmin-only: spin up a new tenant + its first admin."""
    slug = payload.slug or service._slugify(payload.name)
    if await service.get_organization_by_slug(db, slug):
        raise HTTPException(status.HTTP_409_CONFLICT, "Organization slug already exists")
    if await auth_service.get_user_by_email(db, payload.admin_email):
        raise HTTPException(status.HTTP_409_CONFLICT, "Admin email already registered")
    return await service.create_organization_with_admin(db, payload)


@router.get("", response_model=list[OrganizationRead])
async def list_organizations(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role(Role.SUPERADMIN)),
):
    """Superadmin-only: list every tenant on the platform."""
    return await service.list_organizations(db)
