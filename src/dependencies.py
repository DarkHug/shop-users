from http import HTTPStatus
from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.dtos.auth import VerifiedTokenReturnDTO
from src.exceptions.auth import AccessTokenExpired, AccessTokenInvalid
from src.models.enums import UserRole
from src.services.user_service import UserService

security = HTTPBearer()


@inject
async def get_current_user(
        service: FromDishka[UserService],
        credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]) -> VerifiedTokenReturnDTO:
    token = credentials.credentials
    try:
        res = service.verify_access_token(token)
    except (AccessTokenExpired, AccessTokenInvalid) as e:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail="Invalid credentials",
        ) from e
    return res


class UserRoleChecker:
    def __init__(self, roles: list[UserRole]):
        self.roles = roles

    async def __call__(self, user: Annotated[VerifiedTokenReturnDTO, Depends(get_current_user)]):
        if user.role not in self.roles:
            raise HTTPException(
                status_code=HTTPStatus.FORBIDDEN,
                detail="User is not authorized to access this resource",
            )
        return user
