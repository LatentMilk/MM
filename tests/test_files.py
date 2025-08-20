import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User, Role, File, Visibility
from app.core.auth import get_password_hash
from io import BytesIO

@pytest.mark.asyncio
async def test_upload_file(test_client: TestClient, db_session: AsyncSession):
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

    # Тестируем /files/upload
    file_content = b"Test PDF content"
    files = {"file": ("test.pdf", BytesIO(file_content), "application/pdf")}
    data = {"visibility": "PRIVATE"}
    response = test_client.post("/files/upload", files=files, data=data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert "file_id" in response.json()

@pytest.mark.asyncio
async def test_list_files(test_client: TestClient, db_session: AsyncSession):
    # Создаем тестового пользователя
    user = User(
        username="testuser",
        password_hash=get_password_hash("testpassword"),
        role=Role.USER,
    )
    db_session.add(user)
    await db_session.commit()

    # Создаем тестовый файл
    file = File(
        owner_id=user.id,
        visibility=Visibility.PRIVATE,
        file_name="test.pdf",
        file_size=100,
        file_type="application/pdf",
        s3_key="files/test/test.pdf",
    )
    db_session.add(file)
    await db_session.commit()

    # Получаем токен
    response = test_client.post("/auth/login", data={"username": "testuser", "password": "testpassword"})
    token = response.json()["access_token"]

    # Тестируем /files/
    response = test_client.get("/files/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["file_name"] == "test.pdf"