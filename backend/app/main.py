"""FastAPI application entry point. `uvicorn app.main:app` imports the `app` object below."""

from fastapi import FastAPI

from app.routers import health

app = FastAPI(title="Data Grid Admin API", version="0.1.0")

# Every router is mounted under /api so the frontend dev server can proxy one prefix.
app.include_router(health.router, prefix="/api")
