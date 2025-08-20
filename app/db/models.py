from sqlalchemy import Column, String, Integer, Enum, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase
import enum
import uuid
from datetime import datetime


class Base(AsyncAttrs, DeclarativeBase):
    pass


class Role(enum.Enum):
    USER = "USER"
    MANAGER = "MANAGER"
    ADMIN = "ADMIN"


class Visibility(enum.Enum):
    PRIVATE = "PRIVATE"
    DEPARTMENT = "DEPARTMENT"
    PUBLIC = "PUBLIC"


class Department(Base):
    __tablename__ = "departments"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False)
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id"))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class File(Base):
    __tablename__ = "files"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id"))
    visibility = Column(Enum(Visibility), nullable=False)
    file_name = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String, nullable=False)
    s3_key = Column(String, nullable=False)
    download_count = Column(Integer, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class FileMetadata(Base):
    __tablename__ = "file_metadata"
    file_id = Column(UUID(as_uuid=True), ForeignKey("files.id"), primary_key=True)
    pages_count = Column(Integer)
    paragraphs_count = Column(Integer)
    tables_count = Column(Integer)
    title = Column(String)
    author = Column(String)
    created_date = Column(DateTime)
    created_by_program = Column(String)
