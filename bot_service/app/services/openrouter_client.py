"""Клиент для взаимодействия с OpenRouter API."""

import logging
import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

class OpenRouterError(RuntimeError):
    """Ошибка взаимодействия с OpenRouter."""
    pass

def call_openrouter(prompt: str) -> str:
    """
    Синхронный запрос к OpenRouter.

    Возвращает текст ответа модели.
    """

    url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "HTTP-Referer": settings.OPENROUTER_SITE_URL,
        "X-Title": settings.OPENROUTER_APP_NAME,
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, json=payload, headers=headers)

        if response.status_code != 200:
            logger.error(
                "OpenRouter error: status=%s body=%s",
                response.status_code,
                response.text,
            )
            raise OpenRouterError(
                "OpenRouter API error"
            )

        data = response.json()

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            logger.exception("Invalid OpenRouter response format: %s", data)
            raise OpenRouterError("Unexpected")

    except httpx.TimeoutException:
        logger.exception("OpenRouter timeout")
        raise OpenRouterError("OpenRouter timeout")

    except httpx.RequestError:
        logger.exception("OpenRouter network error")
        raise OpenRouterError("Network error while calling OpenRouter")