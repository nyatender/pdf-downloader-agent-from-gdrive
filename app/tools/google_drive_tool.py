"""Google Drive operations tool"""
import io
import re
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from loguru import logger

from app.config import SCOPES, CREDENTIALS_FILE, TOKEN_FILE


class GoogleDriveTool:
    """Handle all Google Drive file operations."""

    def __init__(self):
        self.service = None
        self._authenticate()

    # ------------------------------------------------------------------
    # Authentication
    # ------------------------------------------------------------------

    def _authenticate(self):
        """Authenticate with Google Drive API using OAuth 2.0."""
        creds = None

        if TOKEN_FILE.exists():
            creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing Google Drive credentials...")
                creds.refresh(Request())
            else:
                if not CREDENTIALS_FILE.exists():
                    raise FileNotFoundError(
                        f"Credentials file not found at {CREDENTIALS_FILE}.\n"
                        "Please download it from Google Cloud Console.\n"
                        "See SETUP_GUIDE.md for instructions."
                    )
                logger.info("Opening browser for Google OAuth login...")
                flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
                creds = flow.run_local_server(port=0)

            # Save token for next run
            TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(TOKEN_FILE, "w") as token:
                token.write(creds.to_json())
            logger.success("Google Drive authentication successful")

        self.service = build("drive", "v3", credentials=creds)

    # ------------------------------------------------------------------
    # File ID extraction
    # ------------------------------------------------------------------

    def extract_file_id(self, url: str) -> Optional[str]:
        """
        Extract Google Drive file ID from a URL.

        Supports:
          https://drive.google.com/file/d/FILE_ID/view
          https://drive.google.com/file/d/FILE_ID/edit
          https://drive.google.com/open?id=FILE_ID
        """
        for pattern in [r"/file/d/([a-zA-Z0-9_-]+)", r"id=([a-zA-Z0-9_-]+)"]:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        logger.warning(f"Could not extract file ID from URL: {url}")
        return None

    # ------------------------------------------------------------------
    # Download helpers
    # ------------------------------------------------------------------

    def get_file_metadata(self, file_id: str) -> dict:
        """Fetch file metadata (name, mimeType, size) from Google Drive."""
        metadata = self.service.files().get(
            fileId=file_id,
            fields="id, name, mimeType, size"
        ).execute()
        logger.info(f"Metadata retrieved: {metadata.get('name')}")
        return metadata

    def download_file(self, file_id: str, destination: Path) -> Path:
        """
        Download a file from Google Drive by its ID.

        Returns the path to the downloaded file.
        """
        metadata = self.get_file_metadata(file_id)
        filename = metadata.get("name", f"file_{file_id}")
        file_path = destination / filename

        logger.info(f"Downloading '{filename}' (ID: {file_id}) ...")

        request = self.service.files().get_media(fileId=file_id)
        with io.FileIO(str(file_path), "wb") as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                status, done = downloader.next_chunk()
                if status:
                    logger.debug(f"  Progress: {int(status.progress() * 100)}%")

        logger.success(f"Downloaded: {filename} → {file_path}")
        return file_path

    def download_rtf_from_url(self, drive_url: str, destination: Path) -> Path:
        """Download an RTF file given its Google Drive share URL."""
        file_id = self.extract_file_id(drive_url)
        if not file_id:
            raise ValueError(f"Invalid Google Drive URL: {drive_url}")
        return self.download_file(file_id, destination)

    def download_pdf_from_url(
        self,
        drive_url: str,
        destination: Path,
        custom_filename: Optional[str] = None,
    ) -> Path:
        """
        Download a PDF given its Google Drive share URL.

        If custom_filename is provided the downloaded file is renamed to it.
        """
        file_id = self.extract_file_id(drive_url)
        if not file_id:
            raise ValueError(f"Invalid Google Drive URL: {drive_url}")

        file_path = self.download_file(file_id, destination)

        if custom_filename:
            if not custom_filename.endswith(".pdf"):
                custom_filename = f"{custom_filename}.pdf"
            new_path = destination / custom_filename
            file_path.rename(new_path)
            file_path = new_path
            logger.info(f"Renamed → {file_path.name}")

        return file_path
