from fastapi import APIRouter, Depends, UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import get_current_user
from app.db.models import User
from app.db.session import get_db
from app.models.file import FileUpload, FileResponse
from app.services.file_service import FileService

router = APIRouter(prefix="/files", tags=["Files"])

@router.post("/upload", response_model=dict)
async def upload_file(
    file: UploadFile,
    data: FileUpload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Загрузка файла с проверкой прав."""
    file_service = FileService()
    file_id = await file_service.upload_file(file, data, current_user, db)
    return {"file_id": file_id}

@router.get("/{file_id}", response_model=FileResponse)
async def get_file(
    file_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Получение информации о файле."""
    file_service = FileService()
    return await file_service.get_file(file_id, current_user, db)

@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Скачивание файла по ID."""
    file_service = FileService()
    url = await file_service.download_file(file_id, current_user, db)
    return {"download_url": url}

@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Удаление файла."""
    file_service = FileService()
    await file_service.delete_file(file_id, current_user, db)
    return {"message": "File deleted"}

@router.get("/", response_model=list[FileResponse])
async def list_files(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Список доступных файлов."""
    file_service = FileService()
    return await file_service.list_files(current_user, db)