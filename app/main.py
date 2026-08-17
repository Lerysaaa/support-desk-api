from fastapi import FastAPI

from app.api.routes import tickets, users
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="REST API for managing support tickets, users and comments.",
)

app.include_router(users.router, prefix="/api/v1")
app.include_router(tickets.router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "version": settings.app_version}
