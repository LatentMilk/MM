from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models import User, Department
from app.core.auth import get_password_hash
from app.models.user import UserCreate
from fastapi import HTTPException, status


class UserService:
    async def create_user(self, user_data: UserCreate, db: AsyncSession):
        """Создает нового пользователя."""
        result = await db.execute(select(User).filter(User.username == user_data.username))
        if result.scalars().first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

        if user_data.department_id:
            result = await db.execute(select(Department).filter(Department.id == user_data.department_id))
            if not result.scalars().first():
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department does not exist")

        user = User(
            username=user_data.username,
            password_hash=get_password_hash(user_data.password),
            role=user_data.role,
            department_id=user_data.department_id,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user