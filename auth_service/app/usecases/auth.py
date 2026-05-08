"""Бизнес-логика Auth Service."""

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.core.exceptions import (
    UserAlreadyExistsError,
    InvalidCredentialsError,
    UserNotFoundError,
)
from app.repositories.users import UsersRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserPublic


class AuthUseCase:
    """Usecase слой авторизации."""
    def __init__(self, users_repo: UsersRepository) -> None:
        self._users_repo = users_repo

    async def register(self, email: str, password: str) -> TokenResponse:
        """Регистрация пользователя."""
        existing = await self._users_repo.get_by_email(email)

        if existing:
            raise UserAlreadyExistsError()

        user = await self._users_repo.create(
            email=email,
            password_hash=hash_password(password)
        )

        token = create_access_token(sub=str(user.id), role=user.role)

        return TokenResponse(access_token=token)

    async def login(self, email: str, password: str) -> TokenResponse:
        """Логин пользователя, возвращает JWT."""
        user = await self._users_repo.get_by_email(email)

        if not user:
            raise InvalidCredentialsError()

        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()

        token = create_access_token(sub=str(user.id), role=user.role)

        return TokenResponse(access_token=token)

    async def me(self, user_id: int) -> UserPublic:
        """Получение текущего пользователя."""
        user = await self._users_repo.get_by_id(user_id)

        if not user:
            raise UserNotFoundError()

        return UserPublic.model_validate(user)
