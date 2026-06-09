import re

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import service as auth_service
from app.auth.roles import Role
from app.organizations.models import Organization
from app.organizations.schemas import OrganizationCreate


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "org"


async def get_organization_by_slug(db: AsyncSession, slug: str) -> Organization | None:
    result = await db.execute(select(Organization).where(Organization.slug == slug))
    return result.scalar_one_or_none()


async def list_organizations(db: AsyncSession) -> list[Organization]:
    result = await db.execute(select(Organization).order_by(Organization.created_at))
    return list(result.scalars().all())


async def create_organization_with_admin(
    db: AsyncSession, payload: OrganizationCreate
) -> Organization:
    """Create a tenant and provision its first ADMIN user."""
    slug = payload.slug or _slugify(payload.name)

    org = Organization(name=payload.name, slug=slug)
    db.add(org)
    await db.flush()  # assign org.id without ending the transaction

    await auth_service.create_user(
        db,
        email=payload.admin_email,
        password=payload.admin_password,
        role=Role.ADMIN,
        organization_id=org.id,
        full_name=payload.admin_full_name,
    )

    await db.refresh(org)
    return org
