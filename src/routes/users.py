from http import HTTPStatus
from typing import Annotated

from dishka.integrations.fastapi import FromDishka, DishkaRoute
from fastapi import APIRouter, HTTPException
from fastapi.params import Depends

from src.dependencies import get_current_user, UserRoleChecker
from src.dtos.auth import TokenReturnDTO, RefreshTokenRequestDTO, VerifiedTokenReturnDTO
from src.dtos.users import UserCreateDTO, UserReadDTO, UserLoginDTO
from src.exceptions.auth import RefreshTokenExpired, RefreshTokenReused, RefreshTokenNotFound
from src.exceptions.users import EmailAlreadyExistsException, UsernameAlreadyExistsException, EmailNotFoundException, \
    UserAccessDeniedException
from src.exceptions.users import InvalidCredentialsException
from src.models.enums import UserRole
from src.services.user_service import UserService

router = APIRouter(
    prefix="/users",
    tags=["users"],
    route_class=DishkaRoute,
)


@router.post("/", status_code=HTTPStatus.CREATED)
async def create_user(dto: UserCreateDTO, service: FromDishka[UserService]):
    try:
        await service.create(dto)
    except (EmailAlreadyExistsException, UsernameAlreadyExistsException) as e:

        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail=e.message,
        )


@router.get("/", status_code=HTTPStatus.OK, response_model=UserReadDTO)
async def get_user_by_email(email: str, service: FromDishka[UserService]):
    try:
        return await service.get_by_email(email=email)
    except EmailNotFoundException as e:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=e.message,
        )


@router.post("/login", status_code=HTTPStatus.OK, response_model=TokenReturnDTO)
async def login(dto: UserLoginDTO, service: FromDishka[UserService]):
    try:
        return await service.login(email=dto.email, password=dto.password)
    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail=e.message,
        )
    except UserAccessDeniedException as e:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail=e.message,
        )


@router.get("/me", response_model=VerifiedTokenReturnDTO)
async def get_me(user: Annotated[VerifiedTokenReturnDTO, Depends(get_current_user)]):
    return user


@router.post("/refresh", response_model=TokenReturnDTO)
async def refresh(service: FromDishka[UserService], dto: RefreshTokenRequestDTO):
    try:
        return await service.refresh_tokens(dto.refresh_token)
    except (RefreshTokenReused, RefreshTokenNotFound, RefreshTokenExpired) as e:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail=e.message,
        )
    except UserAccessDeniedException as e:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail=e.message,
        )


@router.get("/admin-only", response_model=VerifiedTokenReturnDTO)
async def admin_only(user: Annotated[VerifiedTokenReturnDTO, Depends(UserRoleChecker([UserRole.ADMIN]))]):
    return user


@router.get("/seller-or-admin", response_model=VerifiedTokenReturnDTO)
async def seller_or_admin(
        user: Annotated[VerifiedTokenReturnDTO, Depends(UserRoleChecker([UserRole.ADMIN, UserRole.SELLER]))]):
    return user


@router.post("/logout", status_code=HTTPStatus.NO_CONTENT)
async def logout(service: FromDishka[UserService], dto: RefreshTokenRequestDTO):
    try:
        return await service.logout(dto.refresh_token)
    except RefreshTokenNotFound as e:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=e.message,
        )
