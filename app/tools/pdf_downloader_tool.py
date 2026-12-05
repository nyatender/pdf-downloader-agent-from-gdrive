"""PDF downloader tool – tries Google Drive API first, falls back to HTTP."""
import time
from pathlib import Path
from typing import Optional

import httpx
from loguru import logger

from app.config import (
    CHUNK_SIZE,
    MAX_RETRIES,
    MIN_PDF_SIZE,
    PDF_SIGNATURE,
    REQUEST_TIMEOUT,
    RETRY_DELAY,
)
from app.tools.google_drive_tool import GoogleDriveTool


class PdfDownloaderTool:
    """Download PDFs using the most appropriate strategy."""

    def __init__(self):
        self.google_drive_tool = GoogleDriveTool()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def download(self, url: str, destination: Path, filename: Optional[str] = None) -> Path:
        """
        Download a PDF from *url* into *destination*.

        Chooses Google Drive API for drive.google.com links,
        direct HTTP for everything else.
        """
        logger.info(f"Downloading PDF: {url}")
        if "drive.google.com" in url:
            return self._download_from_google_drive(url, destination, filename)
        return self._download_direct(url, destination, filename)

    # ------------------------------------------------------------------
    # Strategy: Google Drive API
    # ------------------------------------------------------------------

    def _download_from_google_drive(
        self, url: str, destination: Path, filename: Optional[str]
    ) -> Path:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                file_path = self.google_drive_tool.download_pdf_from_url(
                    url, destination, filename
                )
                if self._validate_pdf(file_path):
                    logger.success(f"✓ Drive download: {file_path.name}")
                    return file_path
                file_path.unlink(missing_ok=True)
                raise ValueError("Downloaded file is not a valid PDF")
            except Exception as e:
                logger.warning(f"Attempt {attempt}/{MAX_RETRIES} failed: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                else:
                    raise

    # ------------------------------------------------------------------
    # Strategy: Direct HTTP
    # ------------------------------------------------------------------

    def _download_direct(
        self, url: str, destination: Path, filename: Optional[str]
    ) -> Path:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                with httpx.Client(follow_redirects=True, timeout=REQUEST_TIMEOUT) as client:
                    response = client.get(url)
                    response.raise_for_status()

                    if not filename:
                        cd = response.headers.get("content-disposition", "")
                        if "filename=" in cd:
                            filename = cd.split("filename=")[1].strip('"')
                        else:
                            filename = url.split("/")[-1].split("?")[0] or "download.pdf"

                    if not filename.endswith(".pdf"):
                        filename = f"{filename}.pdf"

                    file_path = destination / filename
                    file_path.write_bytes(response.content)

                    if self._validate_pdf(file_path):
                        logger.success(f"✓ HTTP download: {file_path.name}")
                        return file_path

                    file_path.unlink(missing_ok=True)
                    raise ValueError("Downloaded file is not a valid PDF")

            except Exception as e:
                logger.warning(f"Attempt {attempt}/{MAX_RETRIES} failed: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                else:
                    raise

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _validate_pdf(self, file_path: Path) -> bool:
        """Return True if file exists, is large enough, and starts with %PDF-."""
        try:
            if file_path.stat().st_size < MIN_PDF_SIZE:
                logger.warning(f"File too small: {file_path}")
                return False
            with open(file_path, "rb") as f:
                if not f.read(5).startswith(PDF_SIGNATURE):
                    logger.warning(f"Missing PDF signature: {file_path}")
                    return False
            return True
        except Exception as e:
            logger.error(f"PDF validation error: {e}")
            return False

    # ------------------------------------------------------------------
    # Utility
    # ------------------------------------------------------------------

    def get_safe_filename(self, url: str, context_name: Optional[str] = None) -> str:
        """Generate a safe filename from context name or URL."""
        if context_name:
            safe = "".join(c for c in context_name if c.isalnum() or c in " -_.")
            safe = safe.strip()
            return safe if safe.endswith(".pdf") else f"{safe}.pdf"

        if "drive.google.com" in url:
            file_id = self.google_drive_tool.extract_file_id(url)
            return f"drive_{file_id}.pdf"

        filename = url.split("/")[-1].split("?")[0]
        return filename if filename.endswith(".pdf") else f"{filename}.pdf"
