from datetime import datetime, timedelta, UTC

from jose import jwt
import pytest

from app.core.config import settings
from app.core.jwt import decode_and_validate


def make_token(payload: dict) -> str:
    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG,
    )


def test_decode_valid_token():
    payload = {
        "sub": "123",
        "role": "user",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }

    token = make_token(payload)

    decoded = decode_and_validate(token)

    assert decoded["sub"] == "123"
    assert decoded["role"] == "user"


def test_invalid_token():
    with pytest.raises(ValueError):
        decode_and_validate("invalid.token")


def test_expired_token():
    payload = {
        "sub": "123",
        "role": "user",
        "iat": datetime.now(UTC) - timedelta(hours=1),
        "exp": datetime.now(UTC) - timedelta(minutes=1),
    }

    token = make_token(payload)

    with pytest.raises(ValueError):
        decode_and_validate(token)


def test_missing_sub():
    payload = {
        "role": "user",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }

    token = make_token(payload)

    with pytest.raises(ValueError):
        decode_and_validate(token)


def test_wrong_signature():
    payload = {
        "sub": "123",
        "role": "user",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }

    token = jwt.encode(
        payload,
        "wrong-secret",
        algorithm=settings.JWT_ALG,
    )

    with pytest.raises(ValueError):
        decode_and_validate(token)