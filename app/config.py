"""Configuration settings for PDF Downloader Agent"""
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent
DOWNLOAD_FOLDER = BASE_DIR / "DownloadedFiles"
LOG_FOLDER = BASE_DIR / "logs"
CREDENTIALS_FOLDER = BASE_DIR / "credentials"
DATABASE_FILE = BASE_DIR / "downloads.db"

# Create directories if they don't exist
DOWNLOAD_FOLDER.mkdir(exist_ok=True)
LOG_FOLDER.mkdir(exist_ok=True)
CREDENTIALS_FOLDER.mkdir(exist_ok=True)

# Google Drive API settings
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
CREDENTIALS_FILE = CREDENTIALS_FOLDER / "credentials.json"
TOKEN_FILE = CREDENTIALS_FOLDER / "token.json"

# Download settings
MAX_CONCURRENT_DOWNLOADS = 5
CHUNK_SIZE = 1024 * 1024  # 1MB chunks
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds

# Browser automation settings
HEADLESS_BROWSER = True
BROWSER_TIMEOUT = 30000  # milliseconds
DOWNLOAD_TIMEOUT = 120000  # 2 minutes for PDF downloads

# PDF validation
PDF_SIGNATURE = b'%PDF-'
MIN_PDF_SIZE = 1024  # 1KB

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
