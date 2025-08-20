from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    MINIO_ENDPOINT: str
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    JWT_SECRET_KEY: str
    JWT_EXPIRE_MINUTES: int = 30  # Время жизни JWT-токена в минутах
    JWT_ALGORITHM: str = "HS256"  # Алгоритм подписи JWT

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
print(f"Loaded DATABASE_URL: {settings.DATABASE_URL}")