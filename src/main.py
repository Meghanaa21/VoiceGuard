from fastapi import FastAPI

from src.api.routes import router

app = FastAPI(
    title="VoiceGuard",
    description="Safety and invariant verification for AI voice agents",
    version="0.1.0",
)

app.include_router(router)


@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "service": "VoiceGuard"
    }