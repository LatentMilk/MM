from fastapi import FastAPI
from app.api import auth, files, users

app = FastAPI(
    title="File Storage API",
    description="API for file storage with metadata extraction",
)

app.include_router(auth.router)
app.include_router(files.router)
app.include_router(users.router)


@app.get("/health")
async def health_check():
    """Проверка состояния API."""
    return {"status": "ok"}
