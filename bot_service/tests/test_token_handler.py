from datetime import datetime, timedelta, UTC
from unittest.mock import AsyncMock, MagicMock

from jose import jwt
import pytest

from app.bot.handlers import cmd_token
from app.core.config import settings


@pytest.mark.asyncio
async def test_token_handler_saves_token(
    fake_redis,
    patch_redis,
):
    payload = {
        "sub": "123",
        "role": "user",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG,
    )

    message = MagicMock()

    message.text = f"/token {token}"
    message.from_user.id = 777
    message.answer = AsyncMock()

    await cmd_token(message)

    saved = await fake_redis.get("token:777")

    assert saved == token

    message.answer.assert_awaited()


@pytest.mark.asyncio
async def test_token_handler_invalid_token(
    fake_redis,
    patch_redis,
):
    message = MagicMock()

    message.text = "/token invalid-token"
    message.from_user.id = 777
    message.answer = AsyncMock()

    await cmd_token(message)

    saved = await fake_redis.get("token:777")

    assert saved is None

    message.answer.assert_awaited()


@pytest.mark.asyncio
async def test_text_handler_without_token(
    fake_redis,
    patch_redis,
):
    message = MagicMock()

    message.text = "hello"
    message.from_user.id = 1
    message.chat.id = 1
    message.answer = AsyncMock()

    await cmd_token(message)

    message.answer.assert_awaited()

    args = message.answer.await_args.args

    assert "токен" in args[0].lower()