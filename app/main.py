"""
SVTPlay-dl Web GUI - Main Application
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI(
    title="SVTPlay-dl Web GUI",
    description="Web interface for downloading videos from Swedish streaming services",
    version="0.1.0"
)

# API routes will be added here
# from app.api import routes
# app.include_router(routes.router, prefix="/api")

# Serve static files
static_path = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")


@app.get("/")
async def root():
    """Serve the main page"""
    index_path = os.path.join(static_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "SVTPlay-dl Web GUI", "status": "running"}


@app.get("/api/status")
async def status():
    """Health check endpoint"""
    return {
        "status": "ok",
        "version": "0.1.0"
    }
