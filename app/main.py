from fastapi import FastAPI

from app.api.routes import health, logs

app = FastAPI(title="Log Viewer API", version="1.0.0")

app.include_router(logs.router, prefix="/logs", tags=["logs"])
app.include_router(health.router, tags=["health"])

