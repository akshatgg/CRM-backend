"""Seed the first SUPERADMIN.

The superadmin is the platform owner — it has no organization and is the only
account that can create tenants (organizations). Run once after migrations:

    poetry run python -m scripts.seed

Credentials come from SUPERADMIN_EMAIL / SUPERADMIN_PASSWORD (see .env / config).
"""

import asyncio

import app.models  # noqa: F401  — registers every ORM model (FK resolution)
from app.auth import service as auth_service
from app.auth.roles import Role
from app.core.config import settings
from app.core.database import AsyncSessionLocal


async def main() -> None:
    async with AsyncSessionLocal() as db:
        existing = await auth_service.get_user_by_email(db, settings.SUPERADMIN_EMAIL)
        if existing:
            print(f"Superadmin already exists: {settings.SUPERADMIN_EMAIL}")
            return

        await auth_service.create_user(
            db,
            email=settings.SUPERADMIN_EMAIL,
            password=settings.SUPERADMIN_PASSWORD,
            role=Role.SUPERADMIN,
            organization_id=None,
            full_name="Platform Superadmin",
        )
        print(f"✓ Superadmin created: {settings.SUPERADMIN_EMAIL}")
        print("  Change SUPERADMIN_PASSWORD in .env before any real deployment.")


if __name__ == "__main__":
    asyncio.run(main())
