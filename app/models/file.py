from pydantic import BaseModel
from enum import Enum
from uuid import UUID
from datetime import datetime
from typing import Optional

class Visibility(str, Enum):
    PRIVATE = "PRIVATE"
    DEPARTMENT = "DEPARTMENT"
    PUBLIC = "PUBLIC"

class FileUpload(BaseModel):
    visibility: Visibility

class FileResponse(BaseModel):
    id: UUID
    owner_id: UUID
    department_id: Optional[UUID]
    visibility: Visibility
    file_name: str
    file_size: int
    file_type: str
    download_count: int
    created_at: datetime

    class Config:
        orm_mode = True

class FileMetadataResponse(BaseModel):
    file_id: UUID
    pages_count: Optional[int]
    paragraphs_count: Optional[int]
    tables_count: Optional[int]
    title: Optional[str]
    author: Optional[str]
    created_date: Optional[datetime]
    created_by_program: Optional[str]

    class Config:
        orm_mode = True