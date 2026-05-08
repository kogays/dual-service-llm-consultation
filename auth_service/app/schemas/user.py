"""Публичные схемы пользователя."""

import datetime

from pydantic import BaseModel, EmailStr


class UserPublic(BaseModel):
    """Публичное представление пользователя."""
    id: int
    email: EmailStr
    role: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}
