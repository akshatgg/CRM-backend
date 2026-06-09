from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import service
from app.auth.dependencies import get_current_user, require_role
from app.auth.models import User
from app.auth.roles import Role
from app.auth.schemas import Token, UserCreate, UserRead
from app.core.database import get_db
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> Token:
    """Exchange email (as `username`) + password for a JWT access token."""
    user = await service.authenticate(db, form.username, form.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    token = create_access_token(
        subject=str(user.id),
        role=user.role,
        organization_id=str(user.organization_id) if user.organization_id else None,
    )
    return Token(access_token=token)


@router.get("/me", response_model=UserRead)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    payload: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(Role.ADMIN)),
) -> User:
    """Admin creates a member (USER or ADMIN) inside their OWN organization."""
    if payload.role == Role.SUPERADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Cannot create a superadmin")
    if await service.get_user_by_email(db, payload.email):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    return await service.create_user(
        db,
        email=payload.email,
        password=payload.password,
        role=payload.role,
        organization_id=current_user.organization_id,
        full_name=payload.full_name,
    )


@router.get("/users", response_model=list[UserRead])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(Role.ADMIN)),
) -> list[User]:
    """List members of the caller's own organization."""
    if current_user.organization_id is None:
        return []
    return await service.list_users(db, current_user.organization_id)
