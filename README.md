# File Storage API

**REST API сервис для управления файлами с метаданными, ролями пользователей и уровнями видимости.**

---

## Возможности
- Загрузка и хранение файлов (PDF, DOC, DOCX) с ограничениями по ролям.
- Извлечение метаданных (кол-во страниц, автор, заголовок, дата создания и т.д.).
- Система ролей (USER, MANAGER, ADMIN).
- Уровни видимости файлов (PRIVATE, DEPARTMENT, PUBLIC).
- JWT-аутентификация.
- Асинхронная обработка задач через Celery + Redis.
- Хранение файлов в S3-совместимом хранилище (например, MinIO).

---

## Требования

- [Docker](https://www.docker.com/)
- [Docker Compose](https://docs.docker.com/compose/)
- Python **3.11+** (для локальной разработки)

---

## Запуск в Docker

1. Скопируйте файл окружения:
   ```bash
   cp .env.example .env
   ```
2. Отредактируйте `.env` под свои нужды.
3. Запустите сервисы:
   ```bash
   docker compose up --build
   ```

После запуска API будет доступно по адресу:  
👉 [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI)

---

## Локальная разработка

1. Установите [uv](https://github.com/astral-sh/uv):
   ```bash
   pip install uv
   ```
2. Установите зависимости:
   ```bash
   uv sync
   ```
3. Запустите FastAPI:
   ```bash
   uv run uvicorn app.main:app --reload
   ```
4. Запустите Celery worker для извлечения метаданных:
   ```bash
   uv run celery -A app.tasks.metadata worker --loglevel=info
   ```

---

## Форматирование и линтинг

- Форматирование кода:
  ```bash
  uv run black .
  ```

- Линтинг:
  ```bash
  uv run flake8 .
  ```

---

## Стек технологий
- **FastAPI** — веб-фреймворк
- **SQLAlchemy + Alembic** — ORM и миграции
- **PostgreSQL** — база данных
- **Celery + Redis** — асинхронные задачи
- **S3 (MinIO)** — файловое хранилище
- **Docker Compose** — инфраструктура

---

## Автор
- **Никита Канушин**  
  📧 [nik.kanushin@mail.ru](mailto:nik.kanushin@mail.ru)  
  🌍 [GitHub: LatentMilk](https://github.com/LatentMilk)

---

## Лицензия
Проект распространяется под лицензией **MIT**.
