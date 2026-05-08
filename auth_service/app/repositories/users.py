"""Репозиторий пользователей (уровень доступа к БД)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


class UsersRepository:
    """CRUD операции для User."""
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: int) -> User | None:
        """Получить пользователя по ID."""
        return await self._session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        """Получить пользователя по email."""
        result = await self._session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def create(self, email: str, password_hash: str, role: str = "user") -> User:
        """Создать нового пользователя."""
        user = User(
            email=email,
            password_hash=password_hash,
            role=role
        )

        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user
