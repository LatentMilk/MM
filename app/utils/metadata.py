from PyPDF2 import PdfReader
from docx import Document
import boto3
from botocore.client import Config
from app.core.config import settings
import aiofiles
import os


def extract_pdf_metadata(file_id: str) -> dict:
    """Извлекает метаданные из PDF файла."""
    s3_client = boto3.client(
        "s3",
        endpoint_url=f"http://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        config=Config(signature_version="s3v4"),
    )
    try:
        response = s3_client.get_object(Bucket="files", Key=f"files/{file_id}")
        with aiofiles.tempfile.NamedTemporaryFile("wb", delete=False) as temp_file:
            temp_file.write(response["Body"].read())
            temp_file_path = temp_file.name

        reader = PdfReader(temp_file_path)
        info = reader.metadata
        metadata = {
            "pages_count": len(reader.pages),
            "title": info.title,
            "author": info.author,
            "created_date": info.creation_date,
            "created_by_program": info.producer,
        }
        os.unlink(temp_file_path)
        return {k: v for k, v in metadata.items() if v is not None}
    except Exception as e:
        print(f"Error extracting PDF metadata: {e}")
        return {}


def extract_docx_metadata(file_id: str) -> dict:
    """Извлекает метаданные из DOC/DOCX файла."""
    s3_client = boto3.client(
        "s3",
        endpoint_url=f"http://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        config=Config(signature_version="s3v4"),
    )
    try:
        response = s3_client.get_object(Bucket="files", Key=f"files/{file_id}")
        with aiofiles.tempfile.NamedTemporaryFile("wb", delete=False) as temp_file:
            temp_file.write(response["Body"].read())
            temp_file_path = temp_file.name

        doc = Document(temp_file_path)
        metadata = {
            "paragraphs_count": len(doc.paragraphs),
            "tables_count": len(doc.tables),
            "title": doc.core_properties.title,
            "author": doc.core_properties.author,
            "created_date": doc.core_properties.created,
        }
        os.unlink(temp_file_path)
        return {k: v for k, v in metadata.items() if v is not None}
    except Exception as e:
        print(f"Error extracting DOCX metadata: {e}")
        return {}