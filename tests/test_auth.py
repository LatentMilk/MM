import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User, Role
from app.core.auth import get_password_hash

@pytest.mark.asyncio
async def test_login_success(test_client: TestClient, db_session: AsyncSession):
    # Создаем тестового пользователя
    user = User(
        username="testuser",
        password_hash=get_password_hash("testpassword"),
        role=Role.USER,
    )
    db_session.add(user)
    await db_session.commit()

    # Тестируем /auth/login
    response = test_client.post("/auth/login", data={"username": "testuser", "password": "testpassword"})
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_login_invalid_credentials(test_client: TestClient):
    response = test_client.post("/auth/login", data={"username": "wronguser", "password": "wrongpassword"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"

@pytest.mark.asyncio
async def test_get_me(test_client: TestClient, db_session: AsyncSession):
    # Создаем тестового пользователя
    user = User(
        username="testuser",
        password_hash=get_password_hash("testpassword"),
        role=Role.USER,
    )
    db_session.add(user)
    await db_session.commit()

    # Получаем токен
    response = test_client.post("/auth/login", data={"username": "testuser", "password": "testpassword"})
    token = response.json()["access_token"]

    # Тестируем /auth/me
    response = test_client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
    assert response.json()["role"] == "USER"