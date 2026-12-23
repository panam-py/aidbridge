from fastapi import FastAPI

from app.api.v1.applications import router as app_router
from app.api.v1.documents import router as documents_router

app = FastAPI(title="AidBridge", description="AI-assisted social services intake and case management", version="0.1.0")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(app_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")