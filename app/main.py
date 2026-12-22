from fastapi import FastAPI

from app.api.v1.applications import router as app_router

app = FastAPI(title="AidBridge", description="AI-assisted social services intake and case management", version="0.1.0")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

app.include_router(app_router, prefix="/api/v1")