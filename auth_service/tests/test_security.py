import pytest

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_token,
)


def test_password_hashing():
    password = "secret123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong", hashed) is False


def test_jwt_create_and_decode():
    sub = "123"
    role = "user"

    token = create_access_token(sub=sub, role=role)
    payload = decode_token(token)

    assert payload["sub"] == sub
    assert payload["role"] == role
    assert "iat" in payload
    assert "exp" in payload