"""Базовый класс для всех ORM-моделей SQLAlchemy."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Единая база для всех моделей приложения."""

    pass
