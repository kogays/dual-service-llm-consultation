# LLM Consultation System (Auth + Bot Microservices)

Распределённая система для LLM-консультаций через Telegram-бота.

Архитектура построена на принципах:
- разделение ответственности (Auth / Bot)
- асинхронная обработка задач (Celery)
- event-driven взаимодействие (RabbitMQ)
- stateless bot service
- JWT-based authentication

---

## Auth Service (FastAPI)

Отвечает за аутентификацию и выпуск JWT.

Swagger UI:
http://localhost:8000/docs

### Endpoints

- POST `/auth/register` — регистрация пользователя
- POST `/auth/login` — логин (OAuth2 form-data)
- GET `/auth/me` — текущий пользователь
- GET `/health` — healthcheck

### Особенности

- JWT: `sub`, `role`, `iat`, `exp`
- bcrypt-хеширование паролей
- SQLite (async SQLAlchemy)
- единственный источник генерации токенов

---

## Bot Service (aiogram + Celery)

Telegram-бот с LLM-интеграцией.

### Функции

- `/start` — приветствие
- `/token <JWT>` — сохранение токена в Redis
- обработка пользовательских запросов

### Flow обработки

1. Проверка JWT в Redis
2. Валидация токена
3. Отправка задачи в Celery
4. Запрос к OpenRouter
5. Ответ пользователю в Telegram

---

## ⚙️ Инфраструктура

- Redis — хранение JWT + Celery backend
- RabbitMQ — брокер задач
- Celery Worker — обработка LLM запросов
- OpenRouter — LLM API

---

## Сценарий работы

1. Пользователь регистрируется в Auth Service
2. Получает JWT
3. Отправляет `/token <JWT>` в бота
4. Бот сохраняет токен в Redis
5. Пользователь отправляет запрос
6. Бот публикует задачу в Celery
7. Worker вызывает OpenRouter
8. Ответ отправляется в Telegram

## Установка и запуск проекта

### Предварительные требования

- [Docker](https://docs.docker.com/get-docker/)
- [uv](https://docs.astral.sh/uv/)
- Telegram-бот, созданный через [@BotFather](https://t.me/BotFather)
- API-ключ [OpenRouter](https://openrouter.ai/)

### Клонирование репозитория

```bash
git clone <REPO_URL>
cd project
```

### Настройка переменных окружения

Скопируйте файлы-примеры и заполните секреты:

```bash
cp auth_service/.env.example auth_service/.env
cp bot_service/.env.example bot_service/.env
```

Auth `.env`:

```
JWT_SECRET=your_secret_key
```

Bot `.env`:

```
TELEGRAM_BOT_TOKEN=token
JWT_SECRET=same_as_auth
OPENROUTER_API_KEY=key_openrouter
```


> **Важно:** `JWT_SECRET` должен совпадать в обоих сервисах — иначе Bot Service не сможет валидировать токены, выданные Auth Service.

### Запуск через Docker Compose

```bash
docker compose up --build
```

После запуска будут доступны:

- Auth: http://localhost:8000/docs
- Bot Service Health: http://localhost:8001/health
- RabbitMQ: http://localhost:15672 (guest / guest)




## Тестирование и линтер

Тесты работают **локально без Docker, Redis и RabbitMQ** — все внешние зависимости мокаются.

### Auth Service

```bash
cd auth_service
uv sync
uv run ruff check app/ tests/
uv run pytest -v
```

**Покрывает:**
- bcrypt hashing
- JWT encode/decode
- register/login/me flow
- negative cases (401/409)

### Bot Service

```bash
cd bot_service
uv sync
uv run ruff check app/ tests/
uv run pytest -v
```

**Покрывает:**

### **JWT**:
- valid token
- invalid token
- expired token
- missing sub

### **Handlers**:
- Redis storage (fakeredis)
- Celery dispatch (mock delay)
- no-token rejection

### **Integration**:
- OpenRouter API (respx mocked)

## Скриншоты

### Swagger Auth Service

#### Registration (POST /auth/register)

![Registration](docs/images/register.png)

#### Login (POST /auth/login)

![Login](docs/images/login.png)

#### Current user (GET /auth/me)

![User](docs/images/me.png)

### Telegram Bot

#### Отправка боту JWT-токена и запрос в LLM

![Token](docs/images/telegram.png)


### RabbitMQ

#### Интерфейс управления

![RabbitMQ](docs/images/rabbitmq.png)

### Тесты

#### Тесты Auth service

![Test_auth](docs/images/test_auth.png)

#### Тесты Bot service

![Test_auth](docs/images/test_bot.png)