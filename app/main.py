"""
SVTPlay-dl Web GUI - Main Application
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.api import routes, websocket

app = FastAPI(
    title="SVTPlay-dl Web GUI",
    description="Web interface for downloading videos from Swedish streaming services",
    version="0.1.0"
)

# Include API routes
app.include_router(routes.router)
app.include_router(websocket.router)

# Serve static files
static_path = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_path), name="static")


@app.get("/")
async def root():
    """Serve the main page"""
    return FileResponse(os.path.join(static_path, "index.html"))
