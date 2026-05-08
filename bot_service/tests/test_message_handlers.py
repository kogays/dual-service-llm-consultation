from datetime import datetime, timedelta, UTC
from unittest.mock import AsyncMock, MagicMock

from jose import jwt
import pytest

from app.bot.handlers import handle_text
from app.core.config import settings

@pytest.mark.asyncio
async def test_no_token_blocks_request(
    fake_redis,
    patch_redis,
    mocker,
):
    delay_mock = mocker.patch("app.bot.handlers.llm_request.delay")

    message = MagicMock()
    message.text = "hello"
    message.from_user.id = 1
    message.chat.id = 1
    message.answer = AsyncMock()

    await handle_text(message)

    delay_mock.assert_not_called()

    assert "токен" in message.answer.await_args.args[0].lower()


@pytest.mark.asyncio
async def test_valid_token_dispatches_celery(
    fake_redis,
    patch_redis,
    mocker,
):
    delay_mock = mocker.patch(
        "app.bot.handlers.llm_request.delay"
    )

    token = jwt.encode(
        {
            "sub": "123",
            "role": "user",
            "iat": datetime.now(UTC),
            "exp": datetime.now(UTC) + timedelta(minutes=30),
        },
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG,
    )

    await fake_redis.set("token:1", token)

    message = MagicMock()
    message.text = "hello llm"
    message.from_user.id = 1
    message.chat.id = 777
    message.answer = AsyncMock()

    await handle_text(message)

    delay_mock.assert_called_once_with(
        tg_chat_id=777,
        prompt="hello llm",
    )

    assert "запрос принят" in message.answer.await_args.args[0].lower()