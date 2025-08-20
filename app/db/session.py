from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

print(f"Database session URL: {settings.DATABASE_URL}")
engine = create_async_engine(settings.DATABASE_URL, echo=True)  # Включили echo=True для отладки
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        yield session