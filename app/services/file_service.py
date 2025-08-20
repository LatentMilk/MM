from fastapi import HTTPException, status, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models import File, User, Role, Visibility
from app.models.file import FileUpload
import boto3
from botocore.client import Config
from app.core.config import settings
import uuid
import aiofiles
import os
from celery import Celery

celery = Celery("tasks", broker=settings.REDIS_URL)


class FileService:
    def __init__(self):
        self.s3_client = boto3.client(
            "s3",
            endpoint_url=f"http://{settings.MINIO_ENDPOINT}",
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            config=Config(signature_version="s3v4"),
        )

    async def upload_file(self, file: UploadFile, data: FileUpload, user: User, db: AsyncSession):
        """Загружает файл в MinIO и сохраняет метаданные в БД."""
        # Проверка прав
        if user.role == Role.USER and data.visibility != Visibility.PRIVATE:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Users can only upload private files")
        if user.role == Role.USER and file.content_type not in ["application/pdf"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Users can only upload PDF files")
        max_size_mb = {"USER": 10, "MANAGER": 50, "ADMIN": 100}[user.role.value]
        if file.size > max_size_mb * 1024 * 1024:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"File size exceeds {max_size_mb}MB")

        # Генерация уникального ключа
        s3_key = f"files/{uuid.uuid4()}/{file.filename}"

        # Сохранение файла в MinIO
        async with aiofiles.tempfile.NamedTemporaryFile("wb", delete=False) as temp_file:
            content = await file.read()
            await temp_file.write(content)
            temp_file_path = temp_file.name

        self.s3_client.upload_file(temp_file_path, "files", s3_key)
        os.unlink(temp_file_path)

        # Сохранение в БД
        db_file = File(
            owner_id=user.id,
            department_id=user.department_id,
            visibility=data.visibility,
            file_name=file.filename,
            file_size=file.size,
            file_type=file.content_type,
            s3_key=s3_key,
        )
        db.add(db_file)
        await db.commit()
        await db.refresh(db_file)

        # Запуск Celery-задачи для извлечения метаданных
        celery.send_task("app.tasks.metadata.extract_metadata", args=[str(db_file.id), file.content_type])

        return db_file.id

    async def get_file(self, file_id: str, user: User, db: AsyncSession):
        """Получает информацию о файле с проверкой доступа."""
        result = await db.execute(select(File).filter(File.id == file_id))
        file = result.scalars().first()
        if not file:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

        # Проверка доступа
        if not self.has_access(file, user):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")

        return file

    async def download_file(self, file_id: str, user: User, db: AsyncSession):
        """Генерирует URL для скачивания файла."""
        file = await self.get_file(file_id, user, db)
        url = self.s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": "files", "Key": file.s3_key},
            ExpiresIn=3600,
        )
        file.download_count += 1
        await db.commit()
        return url

    async def delete_file(self, file_id: str, user: User, db: AsyncSession):
        """Удаляет файл с проверкой прав."""
        file = await self.get_file(file_id, user, db)

        # Проверка прав на удаление
        if user.role == Role.USER and file.owner_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        if user.role == Role.MANAGER and file.department_id != user.department_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")

        self.s3_client.delete_object(Bucket="files", Key=file.s3_key)
        await db.delete(file)
        await db.commit()

    async def list_files(self, user: User, db: AsyncSession):
        """Возвращает список доступных файлов."""
        query = select(File)
        if user.role == Role.USER:
            query = query.filter(
                (File.visibility == Visibility.PUBLIC) |
                (File.owner_id == user.id) |
                (File.department_id == user.department_id)
            )
        elif user.role == Role.MANAGER:
            query = query.filter(
                (File.visibility == Visibility.PUBLIC) |
                (File.visibility == Visibility.DEPARTMENT) |
                (File.owner_id == user.id)
            )
        # ADMIN видит все файлы
        result = await db.execute(query)
        return result.scalars().all()

    def has_access(self, file: File, user: User) -> bool:
        """Проверяет доступ к файлу."""
        if user.role == Role.ADMIN:
            return True
        if file.visibility == Visibility.PRIVATE and file.owner_id != user.id:
            return False
        if file.visibility == Visibility.DEPARTMENT and user.department_id != file.department_id and user.role != Role.MANAGER:
            return False
        return True