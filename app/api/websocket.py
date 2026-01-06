"""
WebSocket handler for real-time progress updates
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Optional
import json
import os

from app.services.downloader import Downloader, DownloadRequest, DownloadStatus

router = APIRouter()

# Initialize downloader
download_path = os.getenv("DOWNLOAD_PATH", "/media/video")
downloader = Downloader(base_path=download_path)


class ConnectionManager:
    """Manage WebSocket connections"""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_json(self, websocket: WebSocket, data: dict):
        await websocket.send_json(data)


manager = ConnectionManager()


@router.websocket("/api/ws/download")
async def websocket_download(websocket: WebSocket):
    """
    WebSocket endpoint for downloads with real-time progress

    Client sends: {"url": "...", "folder": "...", "quality": "best"}
    Server sends: {"status": "...", "progress": 0-100, "message": "..."}
    """
    await manager.connect(websocket)

    try:
        while True:
            # Wait for download request from client
            data = await websocket.receive_json()

            url = data.get("url")
            folder = data.get("folder", "")
            quality = data.get("quality", "best")

            if not url:
                await manager.send_json(websocket, {
                    "status": "error",
                    "message": "URL saknas"
                })
                continue

            # Validate URL
            if not url.startswith(("https://www.svtplay.se", "https://svtplay.se")):
                await manager.send_json(websocket, {
                    "status": "error",
                    "message": "Endast SVT Play-URLs stöds för tillfället"
                })
                continue

            # Create download request
            request = DownloadRequest(
                url=url,
                output_path=folder,
                quality=quality
            )

            # Stream progress updates
            async for progress in downloader.download(request):
                await manager.send_json(websocket, {
                    "status": progress.status.value,
                    "progress": progress.progress,
                    "message": progress.message,
                    "filename": progress.filename,
                    "error": progress.error
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        try:
            await manager.send_json(websocket, {
                "status": "error",
                "message": f"Ett fel uppstod: {str(e)}"
            })
        except:
            pass
        manager.disconnect(websocket)
