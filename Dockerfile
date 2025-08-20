FROM python:3.11-slim

WORKDIR /app

ENV PYTHONPATH=/app
# Устанавливаем зависимости для компиляции и curl
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Копируем uv из официального образа
COPY --from=ghcr.io/astral-sh/uv:0.4.18 /uv /bin/uv

# Копируем pyproject.toml и устанавливаем зависимости
COPY pyproject.toml .
COPY uv.lock .
ENV UV_PROJECT_ENVIRONMENT=/usr/local
ENV UV_COMPILE_BYTECODE=1
RUN uv pip install --system .

# Копируем остальной код
COPY . .

# Очищаем временные зависимости
RUN apt-get purge -y gcc curl ca-certificates && apt-get autoremove -y

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]