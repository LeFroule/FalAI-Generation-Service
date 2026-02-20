## Fal.ai Content Generation Service

Асинхронный Python микросервис для генерации изображений и видео через Fal.ai, с системой пользователей и балансом в токенах, вебхуками, рейт-лимитами, метриками Prometheus и логированием с ротацией.

### Стек

- **Python 3.13**
- **FastAPI**
- **SQLAlchemy (async) + PostgreSQL 15**
- **httpx**
- **Prometheus client**
- **pytest**

### Запуск через Docker Compose

```bash
docker compose up --build
```

Сервис будет доступен на `http://localhost:8000`.

Основные эндпоинты:

- `GET /health` — проверка живости
- `POST /webhook/topup` — пополнение баланса пользователя
- `GET /users/me/balance` — получение баланса (требует `X-API-Key`)
- `POST /generate/image` — создание задачи генерации изображения
- `POST /generate/video` — создание задачи генерации видео
- `GET /jobs/{job_id}` — статус задачи
- `GET /metrics` — метрики Prometheus

### Конфигурация

Основные параметры задаются через переменные окружения или `.env` (см. `app/core/config.py`):

- `DATABASE_URL` — строка подключения к БД
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` — параметры PostgreSQL (используются в `docker-compose.yml`)
- `FAL_API_KEY` — ключ Fal.ai

### Тесты

```bash
pytest
```

