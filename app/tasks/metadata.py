from celery import Celery
from app.core.config import settings
import boto3
from botocore.client import Config
from PyPDF2 import PdfReader
from docx import Document
import io
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.db.models import FileMetadata

app = Celery("tasks", broker=settings.REDIS_URL)

@app.task
async def extract_metadata(file_id: str, content_type: str):
    """Extracts metadata from a file and stores it in the database."""
    s3_client = boto3.client(
        "s3",
        endpoint_url=f"http://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        config=Config(signature_version="s3v4"),
    )

    # Download file from MinIO
    response = s3_client.get_object(Bucket="files", Key=f"files/{file_id}/document")
    file_content = response["Body"].read()

    metadata = {}
    if content_type == "application/pdf":
        pdf = PdfReader(io.BytesIO(file_content))
        metadata = {
            "file_id": file_id,
            "pages_count": len(pdf.pages),
            "title": pdf.metadata.get("/Title", ""),
            "author": pdf.metadata.get("/Author", ""),
            "created_date": pdf.metadata.get("/CreationDate", ""),
            "created_by_program": pdf.metadata.get("/Producer", ""),
        }
    elif content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = Document(io.BytesIO(file_content))
        metadata = {
            "file_id": file_id,
            "paragraphs_count": len(doc.paragraphs),
            "tables_count": len(doc.tables),
        }

    # Save metadata to database
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        async with session.begin():
            db_metadata = FileMetadata(**metadata)
            session.add(db_metadata)
            await session.commit()