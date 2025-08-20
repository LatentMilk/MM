import asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.services.user_service import UserService
from app.models.user import UserCreate
from app.db.models import Department, Role
from sqlalchemy.future import select
from app.db.models import User



async def init_admin():
    # Создаём движок и сессию
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        # Проверяем, существует ли отдел
        result = await db.execute(select(Department).filter(Department.name == "Default"))
        department = result.scalars().first()
        if not department:
            department = Department(name="Default")
            db.add(department)
            await db.commit()
            await db.refresh(department)

        # Проверяем, существует ли пользователь
        result = await db.execute(select(User).filter(User.username == "NikitaBest322"))
        user = result.scalars().first()
        if not user:
            user_service = UserService()
            user_data = UserCreate(
                username="NikitaBest322",
                password="SuperSecretPassword123!",  # Смените на безопасный пароль
                role=Role.ADMIN,
                department_id=department.id
            )
            await user_service.create_user(user_data, db)
            print("SuperAdmin user 'NikitaBest322' created successfully.")
        else:
            print("SuperAdmin user 'NikitaBest322' already exists.")


if __name__ == "__main__":
    asyncio.run(init_admin())