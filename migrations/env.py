import sys
import os
from logging.config import fileConfig
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context
from app.db.models import Base
from app.core.config import settings
import asyncio

print(f"Python path: {sys.path}")

# Alembic config
config = context.config
# Используем localhost для локального запуска, db для Docker
db_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:password@localhost:8832/files")
config.set_main_option("sqlalchemy.url", db_url)
print(f"Alembic DATABASE_URL: {db_url}")

fileConfig(config.config_file_name)

# Мета-данные моделей
target_metadata = Base.metadata

# Фильтр для включения только нужных таблиц
def include_object(object, name, type_, reflected, compare_to):
    if type_ == "table":
        return name in [table.name for table in target_metadata.tables.values()]
    return True

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    print(f"Offline migration URL: {url}")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object,
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection):
    """Синхронный запуск миграций внутри async connect."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_object=include_object,
    )

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    """Run migrations in 'online' mode with async engine."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=None,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())