"""Сборка Bot и Dispatcher."""

from aiogram import Bot, Dispatcher

from app.bot.handlers import router as handlers_router
from app.core.config import settings

def create_bot() -> Bot:
    """Создаёт экземпляр Telegram Bot."""
    return Bot(token=settings.BOT_TOKEN)


def create_dispatcher() -> Dispatcher:
    """Создаёт и настраивает Dispatcher."""
    dp = Dispatcher()

    dp.include_router(handlers_router)

    return dp
