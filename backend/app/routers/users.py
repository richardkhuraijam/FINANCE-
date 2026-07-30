"""User management endpoints (admin RBAC)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_roles
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserListResponse, UserResponse, UserRoleUpdateRequest

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "",
    response_model=UserListResponse,
    summary="List all users (admin only)",
)
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    _admin: User = Depends(require_roles(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
) -> UserListResponse:
    repo = UserRepository(db)
    users, total = await repo.list_users(skip=skip, limit=limit)
    return UserListResponse(
        items=[UserResponse.model_validate(u) for u in users],
        total=total,
    )


@router.patch(
    "/{user_id}/role",
    response_model=UserResponse,
    summary="Update a user's role (admin only)",
)
async def update_user_role(
    user_id: str,
    body: UserRoleUpdateRequest,
    current_admin: User = Depends(require_roles(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db),
) -> User:
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if user is None:
        raise NotFoundError("User", user_id)
    if user.id == current_admin.id and body.role != UserRole.ADMIN:
        from app.core.exceptions import AppException
        from fastapi import status

        raise AppException(
            "Cannot demote your own admin account",
            status_code=status.HTTP_400_BAD_REQUEST,
            code="self_demotion",
        )
    return await repo.update_role(user, body.role)
