"""
PDF Downloader Agent
Downloads PDFs from Google Drive links found in an RTF file.

Input options (use one):
  --drive-url   : Google Drive URL to the RTF file (agent downloads it first)
  --rtf-file    : Local path to an already downloaded RTF file (no download needed)

Download modes (for the PDFs inside the RTF):
  --mode public : Files are shared "Anyone with the link" - NO API setup needed
  --mode api    : Files require Google account login     - API setup required
"""

import re
import sys
import time
from pathlib import Path
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor

import httpx
from striprtf.striprtf import rtf_to_text


# ============================================================================
# CONFIGURATION
# ============================================================================

DOWNLOAD_FOLDER = Path("DownloadedFiles")
MAX_RETRIES     = 3
RETRY_DELAY     = 2    # seconds between retries
MAX_CONCURRENT  = 5    # parallel downloads

# Google Drive API (only used in --mode api)
SCOPES           = ['https://www.googleapis.com/auth/drive.readonly']
CREDENTIALS_FILE = Path("credentials/credentials.json")
TOKEN_FILE       = Path("credentials/token.json")


# ============================================================================
# MODE 1 — PUBLIC (no API, no credentials needed)
# Works when files are shared "Anyone with the link"
# ============================================================================

def download_public_file(file_id: str, destination: Path, filename: str) -> Path:
    """Download a publicly shared Google Drive file without any API credentials."""
    url = f"https://drive.google.com/uc?export=download&id={file_id}"

    with httpx.Client(follow_redirects=True, timeout=60) as client:
        response = client.get(url)

        # Google shows a virus scan warning page for large files
        if "virus scan warning" in response.text.lower() or "download_warning" in str(response.url):
            confirm_token = None
            match = re.search(r'confirm=([0-9A-Za-z_\-]+)', response.text)
            if match:
                confirm_token = match.group(1)

            if confirm_token:
                url = f"https://drive.google.com/uc?export=download&confirm={confirm_token}&id={file_id}"
                response = client.get(url)
            else:
                url = f"https://drive.usercontent.google.com/download?id={file_id}&export=download&authuser=0&confirm=t"
                response = client.get(url)

        response.raise_for_status()
        file_path = destination / filename
        file_path.write_bytes(response.content)

    return file_path


# ============================================================================
# MODE 2 — API (requires credentials.json from Google Cloud Console)
# Works for private files that require Google account login
# ============================================================================

def authenticate_google_drive():
    """Authenticate with Google Drive API using OAuth 2.0."""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        print("❌ Missing Google API packages. Run:")
        print("   pip install google-api-python-client google-auth-oauthlib google-auth-httplib2")
        sys.exit(1)

    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                print(f"\n❌ credentials.json not found at: {CREDENTIALS_FILE}")
                print("\nTo set it up:")
                print("  1. Go to https://console.cloud.google.com/")
                print("  2. Create a project → Enable Google Drive API")
                print("  3. Create OAuth 2.0 credentials (Desktop application)")
                print("  4. Download JSON → save as credentials/credentials.json")
                sys.exit(1)

            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            print("\n🌐 Browser will open for Google login...")
            creds = flow.run_local_server(port=0)

        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
        print("✓ Authentication successful\n")

    return build('drive', 'v3', credentials=creds)


def download_api_file(service, file_id: str, destination: Path, filename: Optional[str]) -> Path:
    """Download a file from Google Drive using the API (for private files)."""
    from googleapiclient.http import MediaIoBaseDownload

    if not filename:
        metadata = service.files().get(fileId=file_id, fields='name').execute()
        filename = metadata.get('name', f'file_{file_id}')

    file_path = destination / filename

    request = service.files().get_media(fileId=file_id)
    with open(file_path, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()

    return file_path


# ============================================================================
# SHARED HELPERS
# ============================================================================

def extract_file_id(url: str) -> Optional[str]:
    """Extract Google Drive file ID from a share URL."""
    for pattern in [r'/file/d/([a-zA-Z0-9_-]+)', r'id=([a-zA-Z0-9_-]+)']:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def extract_links_with_names(rtf_file_path: Path) -> List[dict]:
    """
    Parse RTF and group PDF links under their section headers.

    RTF structure expected:
        Distributed Microservices PDF Notes:       <- section heading
        1. RestTemplate: https://drive.google...   <- numbered PDF link
        2. RestClient:   https://drive.google...

        Event Driven Architecture:                 <- next section heading
        1. What is EDA:  https://drive.google...

    Returns list of dicts with keys:
        section, number, name, url, filename
    """
    with open(rtf_file_path, 'r', encoding='utf-8', errors='ignore') as f:
        rtf_content = f.read()

    try:
        plain_text = rtf_to_text(rtf_content)
    except Exception as e:
        print(f"⚠ RTF to text conversion failed: {e}")
        plain_text = rtf_content

    links_data = []

    # Pattern: section header lines
    section_pattern = re.compile(
        r'^([A-Z][^\n]{3,80}(?:PDF Notes.*|Notes link.*|Architecture.*|:))\s*$',
        re.MULTILINE | re.IGNORECASE
    )

    # Pattern: numbered item with inline Google Drive link
    # e.g. "1. RestTemplate: https://drive.google.com/..."
    item_pattern = re.compile(
        r'(\d+)[\.\-\)]\s+([^:\n]{1,80}):\s+(https://drive\.google\.com/\S+)',
        re.IGNORECASE
    )

    # Pattern: numbered item where link is on the next line
    # e.g. "1. RestTemplate\nhttps://drive.google.com/..."
    item_multiline_pattern = re.compile(
        r'(\d+)[\.\-\)]\s+([^\n]{1,80})\n\s*(https://drive\.google\.com/\S+)',
        re.IGNORECASE
    )

    # Collect all section headings with positions
    sections = []
    for m in section_pattern.finditer(plain_text):
        title = m.group(1).strip().rstrip(':').strip()
        if re.match(r'^[-=]+$', title):
            continue
        if 'gitlab' in title.lower() or '1drv' in title.lower():
            continue
        sections.append({'title': title, 'start': m.start(), 'end': m.end()})

    # Set text boundaries for each section
    for i, section in enumerate(sections):
        section['text_start'] = section['end']
        section['text_end']   = sections[i + 1]['start'] if i + 1 < len(sections) else len(plain_text)

    # Extract PDF links within each section
    for section in sections:
        section_text = plain_text[section['text_start']:section['text_end']]
        section_name = section['title']
        found        = {}

        for m in item_pattern.finditer(section_text):
            num = int(m.group(1))
            if num not in found:
                found[num] = {'number': num, 'name': m.group(2).strip(), 'url': m.group(3).strip()}

        for m in item_multiline_pattern.finditer(section_text):
            num = int(m.group(1))
            if num not in found:
                found[num] = {'number': num, 'name': m.group(2).strip(), 'url': m.group(3).strip()}

        for num in sorted(found):
            item = found[num]
            links_data.append({
                'section' : section_name,
                'number'  : item['number'],
                'name'    : item['name'],
                'url'     : item['url'],
                'filename': f"{item['number']}. {item['name']}.pdf"
            })

    # Fallback: flat extraction with no section grouping
    if not links_data:
        print("⚠ Section-based extraction found nothing, falling back to flat extraction...")
        for m in item_pattern.finditer(plain_text):
            links_data.append({
                'section' : 'Uncategorized',
                'number'  : int(m.group(1)),
                'name'    : m.group(2).strip(),
                'url'     : m.group(3).strip(),
                'filename': f"{m.group(1)}. {m.group(2).strip()}.pdf"
            })

    return links_data


def validate_pdf(file_path: Path) -> bool:
    """Return True if file exists, is at least 1KB, and starts with %PDF- header."""
    try:
        if file_path.stat().st_size < 1024:
            return False
        with open(file_path, 'rb') as f:
            return f.read(5).startswith(b'%PDF-')
    except Exception:
        return False


def make_safe_dirname(name: str) -> str:
    """Remove characters invalid in directory names (Windows/Mac/Linux safe)."""
    safe = re.sub(r'[<>:"/\\|?*]', '-', name)
    safe = re.sub(r'[\s-]+', ' ', safe).strip()
    return safe


# ============================================================================
# MAIN WORKFLOW
# ============================================================================

def download_all_pdfs(
    destination   : Path,
    mode          : str            = 'public',
    rtf_drive_url : Optional[str]  = None,
    rtf_file_path : Optional[Path] = None
):
    """
    Main workflow.

    Provide ONE of:
      rtf_drive_url : Google Drive URL to RTF  → downloaded automatically first
      rtf_file_path : Local path to RTF file   → used directly, no download

    mode='public' : No credentials. PDFs must be publicly shared.
    mode='api'    : Uses Google Drive API. Works for private PDFs too.
    """

    print(f"\n{'='*60}")
    print(f"  PDF Downloader Agent  |  mode: {mode.upper()}")
    print(f"{'='*60}\n")

    destination.mkdir(parents=True, exist_ok=True)

    # Authenticate if using API mode
    service = None
    if mode == 'api':
        service = authenticate_google_drive()

    # -------------------------------------------------------------------------
    # Step 1: Get RTF file — from Drive or local disk
    # -------------------------------------------------------------------------
    if rtf_file_path:
        rtf_file = Path(rtf_file_path)
        if not rtf_file.exists():
            print(f"❌ RTF file not found: {rtf_file}")
            return
        print(f"📂 Using local RTF file: {rtf_file}\n")

    elif rtf_drive_url:
        print("📥 Step 1: Downloading RTF file from Google Drive...")
        rtf_file_id = extract_file_id(rtf_drive_url)
        if not rtf_file_id:
            print(f"❌ Could not extract file ID from: {rtf_drive_url}")
            return
        try:
            if mode == 'api':
                rtf_file = download_api_file(service, rtf_file_id, destination, filename=None)
            else:
                rtf_file = download_public_file(rtf_file_id, destination, filename='downloaded.rtf')
            print(f"✓ RTF downloaded: {rtf_file.name}\n")
        except Exception as e:
            print(f"❌ Failed to download RTF: {e}")
            if mode == 'public':
                print("💡 Tip: If the file is private, run with --mode api")
            return
    else:
        print("❌ Provide either --drive-url or --rtf-file")
        return

    # -------------------------------------------------------------------------
    # Step 2: Extract PDF links from RTF
    # -------------------------------------------------------------------------
    print("🔗 Step 2: Extracting PDF links from RTF...")

    links_data = extract_links_with_names(rtf_file)

    if not links_data:
        print("❌ No Google Drive PDF links found in RTF file.")
        print("   Check that the RTF contains actual hyperlinks.")
        return

    # Show section summary
    sections_summary = {}
    for item in links_data:
        s = item['section']
        sections_summary[s] = sections_summary.get(s, 0) + 1

    print(f"✓ Found {len(links_data)} PDF links across {len(sections_summary)} sections:")
    for section, count in sections_summary.items():
        print(f"   📁 {section}  ({count} files)")
    print()

    # -------------------------------------------------------------------------
    # Step 3: Download each PDF into its section subfolder
    # -------------------------------------------------------------------------
    print("⬇  Step 3: Downloading PDFs...\n")

    successful  = 0
    failed      = 0
    failed_list = []

    def download_task(item):
        nonlocal successful, failed
        url      = item['url']
        filename = item['filename']
        section  = item.get('section', 'Uncategorized')
        file_id  = extract_file_id(url)

        if not file_id:
            failed += 1
            print(f"  ✗ Could not extract file ID: {url}")
            return

        # Create subfolder per section
        # e.g. DownloadedFiles/Distributed Microservices PDF Notes/1. RestTemplate.pdf
        section_dir = destination / make_safe_dirname(section)
        section_dir.mkdir(parents=True, exist_ok=True)

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                if mode == 'api':
                    file_path = download_api_file(service, file_id, section_dir, filename)
                else:
                    file_path = download_public_file(file_id, section_dir, filename)

                if validate_pdf(file_path):
                    print(f"  ✓ {section}/{file_path.name}")
                    successful += 1
                    return
                else:
                    file_path.unlink(missing_ok=True)
                    raise ValueError("Downloaded file is not a valid PDF")

            except Exception as e:
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY)
                else:
                    failed += 1
                    failed_list.append(f"{section}/{filename}")
                    print(f"  ✗ {section}/{filename}: {e}")

    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT) as executor:
        list(executor.map(download_task, links_data))

    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------
    print(f"\n{'='*60}")
    print(f"  ✓ Download Complete!")
    print(f"{'='*60}")
    print(f"  Total     : {len(links_data)}")
    print(f"  Successful: {successful}")
    print(f"  Failed    : {failed}")
    print(f"  Saved to  : {destination.resolve()}")

    if failed_list:
        print(f"\n  Failed files:")
        for name in failed_list:
            print(f"    ✗ {name}")
        if mode == 'public':
            print("\n💡 Tip: Some files may be private. Try running with --mode api")

    print()


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Download PDFs from Google Drive links in an RTF file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
INPUT (provide one):
  --drive-url     Google Drive URL to RTF file (agent downloads it first)
  --rtf-file      Local path to RTF file already on disk (no download needed)

MODES (for the PDFs inside the RTF):
  --mode public   PDFs shared "Anyone with the link"  → NO setup needed (default)
  --mode api      PDFs require Google account login   → needs credentials.json

EXAMPLES:
  # RTF on Google Drive
  python simple_downloader.py --drive-url "https://drive.google.com/file/d/YOUR_ID/view"

  # RTF already on local disk
  python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf"

  # Local RTF with custom destination folder
  python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf" --destination "C:\\MyPDFs"

  # Private PDFs (requires credentials.json)
  python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf" --mode api
        """
    )

    parser.add_argument('--drive-url', help='Google Drive URL to the RTF file')
    parser.add_argument('--rtf-file',  help='Local path to an already downloaded RTF file')
    parser.add_argument('--destination', default='DownloadedFiles',
                        help='Root folder to save PDFs (default: DownloadedFiles)')
    parser.add_argument('--mode', choices=['public', 'api'], default='public',
                        help='public = no credentials | api = needs credentials.json (default: public)')

    args = parser.parse_args()

    # Validate: must provide exactly one input source
    if not args.drive_url and not args.rtf_file:
        parser.error("Provide either --drive-url or --rtf-file")
    if args.drive_url and args.rtf_file:
        parser.error("Provide only one of --drive-url or --rtf-file, not both")

    download_all_pdfs(
        destination   = Path(args.destination),
        mode          = args.mode,
        rtf_drive_url = args.drive_url,
        rtf_file_path = Path(args.rtf_file) if args.rtf_file else None
    )
