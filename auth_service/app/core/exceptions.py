from fastapi import HTTPException


class BaseHTTPException(HTTPException):
    """Базовое HTTP-исключение приложения."""
    status_code: int = 500
    detail: str = "Internal server error"

    def __init__(self) -> None:
        super().__init__(status_code=self.status_code, detail=self.detail)


class UserAlreadyExistsError(BaseHTTPException):
    """Пользователь с таким email уже существует."""

    status_code = 409
    detail = "User with this email already exists"


class InvalidCredentialsError(BaseHTTPException):
    """Неверный email или пароль."""

    status_code = 401
    detail = "Invalid email or password"


class InvalidTokenError(BaseHTTPException):
    """Невалидный токен."""

    status_code = 401
    detail = "Invalid token"


class TokenExpiredError(BaseHTTPException):
    """Токен истёк."""

    status_code = 401
    detail = "Token has expired"


class UserNotFoundError(BaseHTTPException):
    """Пользователь не найден."""

    status_code = 404
    detail = "User not found"


class PermissionDeniedError(BaseHTTPException):
    """Доступ запрещён."""

    status_code = 403
    detail = "Permission denied"
