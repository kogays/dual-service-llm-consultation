"""Задачи Celery для обработки LLM-запросов."""

import logging

import httpx

from app.core.config import settings
from app.infra.celery_app import celery_app
from app.services.openrouter_client import OpenRouterError, call_openrouter

logger = logging.getLogger(__name__)


TELEGRAM_API_URL = f"https://api.telegram.org/bot{settings.BOT_TOKEN}/sendMessage"


@celery_app.task(name="app.tasks.llm_tasks.llm_request")
def llm_request(tg_chat_id: int, prompt: str) -> None:
    try:
        llm_answer = call_openrouter(prompt)
    except OpenRouterError as exc:
        logger.exception("OpenRouter error")
        llm_answer = f"Ошибка LLM: {exc}"

    _send_telegram_message(tg_chat_id=tg_chat_id, text=llm_answer)

    logger.info("LLM response sent to chat_id=%s", tg_chat_id)


def _send_telegram_message(*, tg_chat_id: int, text: str) -> None:
    payload = {
        "chat_id": tg_chat_id,
        "text": text,
    }

    try:
        with httpx.Client(timeout=20.0) as client:
            response = client.post(TELEGRAM_API_URL, json=payload)
            response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Failed to send Telegram message from Celery worker")

