"""Обработчики Telegram-сообщений.

Реализует команды /start, /token и обработку текстовых сообщений.
"""

import logging

from aiogram import Router, types
from aiogram.filters import Command

from app.core.jwt import decode_and_validate
from app.infra.redis import get_redis
from app.tasks.llm_tasks import llm_request

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("start"))
async def cmd_start(message: types.Message) -> None:
    """Обработчик команды /start. Приветствует пользователя и описывает порядок работы."""
    await message.answer(
        "Привет! Я бот с большой языковой моделью!.\n"
        "Сначала отправь токен командой: /token <JWT>\n"
        "Потом просто напишите вопрос и я с удовольствием отвечу!"
    )


@router.message(Command("token"))
async def cmd_token(message: types.Message) -> None:
    """Обработчик команды /token <JWT>.
    """
    if message.text is None:
        await message.answer("Пожалуйста, укажите токен: /token <JWT>")
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Пожалуйста, укажите токен: /token <JWT>")
        return

    token = parts[1].strip()

    try:
        decode_and_validate(token)
    except ValueError:
        await message.answer(
            "Токен недействителен или истёк. Пожалуйста, получите новый токен в Auth Service."
        )
        return

    user_id = message.from_user.id
    redis = get_redis()
    await redis.set(f"token:{user_id}", token)

    await message.answer("✅ Токен сохранён")


@router.message()
async def handle_text(message: types.Message) -> None:
    """Основной обработчик текста"""
    user_id = message.from_user.id
    chat_id = message.chat.id
    prompt = message.text or ""

    redis = get_redis()
    token = await redis.get(f"token:{user_id}")

    if not token:
        await message.answer(
            "У вас нет сохранённого токена. "
            "Получите JWT через Auth Service и отправьте токен командой /token <JWT>"
        )
        return

    try:
        decode_and_validate(token)
    except ValueError:
        await message.answer(
            "Токен недействителен или истёк."
            "Получите новый в Auth Service и обновите через /token <JWT>"
        )
        return


    if not prompt.strip():
        await message.answer("Пожалуйста, введите текстовый запрос.")
        return

    llm_request.delay(
        tg_chat_id=chat_id,
        prompt=prompt,
    )

    await message.answer("Запрос принят, обрабатываю LLM...")
