"""
REST API routes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import Optional
import os

from app.services.downloader import Downloader, DownloadRequest

router = APIRouter(prefix="/api")

# Initialize downloader with path from environment
download_path = os.getenv("DOWNLOAD_PATH", "/media/video")
downloader = Downloader(base_path=download_path)


class DownloadRequestBody(BaseModel):
    url: str
    folder: str = ""
    quality: str = "best"


class CreateFolderRequest(BaseModel):
    path: str = ""
    name: str


@router.get("/status")
async def status():
    """Health check"""
    return {
        "status": "ok",
        "download_path": download_path
    }


@router.get("/folders")
async def list_root_folders():
    """List folders in root download directory"""
    folders = downloader.list_folders("")
    return {
        "path": "",
        "folders": folders
    }


@router.get("/folders/{path:path}")
async def list_folders(path: str):
    """List folders in specified path"""
    folders = downloader.list_folders(path)
    return {
        "path": path,
        "folders": folders
    }


@router.post("/folders")
async def create_folder(request: CreateFolderRequest):
    """Create a new folder"""
    try:
        folder = downloader.create_folder(request.path, request.name)
        return {"success": True, "folder": folder}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/download")
async def start_download(request: DownloadRequestBody):
    """
    Start a download (returns immediately, use WebSocket for progress)
    """
    # Validate URL
    if not request.url.startswith(("https://www.svtplay.se", "https://svtplay.se")):
        raise HTTPException(
            status_code=400,
            detail="Endast SVT Play-URLs stöds för tillfället"
        )

    return {
        "success": True,
        "message": "Nedladdning startad. Anslut till WebSocket för progress.",
        "url": request.url,
        "folder": request.folder
    }
