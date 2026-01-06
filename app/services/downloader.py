"""
SVTPlay-dl wrapper service
"""
import asyncio
import os
import re
import subprocess
from dataclasses import dataclass
from typing import AsyncGenerator, Optional
from enum import Enum


class DownloadStatus(str, Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class DownloadProgress:
    status: DownloadStatus
    progress: float  # 0-100
    message: str
    filename: Optional[str] = None
    error: Optional[str] = None


@dataclass
class DownloadRequest:
    url: str
    output_path: str
    quality: str = "best"


class Downloader:
    """Wrapper for svtplay-dl"""

    def __init__(self, base_path: str = "/media/video"):
        self.base_path = base_path
        self.active_downloads: dict[str, DownloadProgress] = {}

    async def download(
        self,
        request: DownloadRequest
    ) -> AsyncGenerator[DownloadProgress, None]:
        """
        Start a download and yield progress updates
        """
        download_id = f"{hash(request.url)}_{hash(request.output_path)}"

        # Build command
        output_path = os.path.join(self.base_path, request.output_path.lstrip('/'))
        os.makedirs(output_path, exist_ok=True)

        cmd = [
            "svtplay-dl",
            "--output", output_path,
            "--force",  # Overwrite existing
        ]

        # Add quality setting
        if request.quality != "best":
            cmd.extend(["--quality", request.quality])

        cmd.append(request.url)

        # Start process
        yield DownloadProgress(
            status=DownloadStatus.PENDING,
            progress=0,
            message="Startar nedladdning..."
        )

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT
            )

            filename = None

            async for line in process.stdout:
                line_text = line.decode('utf-8', errors='ignore').strip()

                if not line_text:
                    continue

                # Parse progress from svtplay-dl output
                progress_info = self._parse_progress(line_text)

                if progress_info:
                    progress, message, detected_filename = progress_info
                    if detected_filename:
                        filename = detected_filename

                    yield DownloadProgress(
                        status=DownloadStatus.DOWNLOADING,
                        progress=progress,
                        message=message,
                        filename=filename
                    )

            await process.wait()

            if process.returncode == 0:
                yield DownloadProgress(
                    status=DownloadStatus.COMPLETED,
                    progress=100,
                    message="Nedladdning klar!",
                    filename=filename
                )
            else:
                yield DownloadProgress(
                    status=DownloadStatus.FAILED,
                    progress=0,
                    message="Nedladdning misslyckades",
                    error=f"Exit code: {process.returncode}"
                )

        except Exception as e:
            yield DownloadProgress(
                status=DownloadStatus.FAILED,
                progress=0,
                message="Ett fel uppstod",
                error=str(e)
            )

    def _parse_progress(self, line: str) -> Optional[tuple[float, str, Optional[str]]]:
        """
        Parse svtplay-dl output to extract progress
        Returns: (progress_percent, message, filename)
        """
        # Match progress pattern: "INFO: 45.2% 123.4MB"
        progress_match = re.search(r'(\d+(?:\.\d+)?)\s*%', line)
        if progress_match:
            progress = float(progress_match.group(1))
            return (progress, f"Laddar ner... {progress:.1f}%", None)

        # Match filename pattern: "INFO: Downloading: filename.mp4"
        filename_match = re.search(r'Downloading:\s*(.+\.(?:mp4|mkv|ts))', line)
        if filename_match:
            filename = filename_match.group(1)
            return (0, f"Fil: {filename}", filename)

        # Match other info
        if "INFO:" in line:
            message = line.replace("INFO:", "").strip()
            return (0, message, None)

        return None

    def list_folders(self, path: str = "") -> list[dict]:
        """List folders in the download directory"""
        full_path = os.path.join(self.base_path, path.lstrip('/'))

        if not os.path.exists(full_path):
            return []

        folders = []
        try:
            for item in os.listdir(full_path):
                item_path = os.path.join(full_path, item)
                if os.path.isdir(item_path):
                    folders.append({
                        "name": item,
                        "path": os.path.join(path, item).lstrip('/')
                    })
        except PermissionError:
            pass

        return sorted(folders, key=lambda x: x["name"].lower())

    def create_folder(self, path: str, name: str) -> dict:
        """Create a new folder"""
        full_path = os.path.join(self.base_path, path.lstrip('/'), name)
        os.makedirs(full_path, exist_ok=True)
        return {
            "name": name,
            "path": os.path.join(path, name).lstrip('/')
        }
