# PDF Downloader Agent

Automatically downloads all PDFs from Google Drive links found inside an RTF file.
PDFs are organized into subfolders matching the section headings in the RTF.

---

## How It Works

```
RTF file (from Google Drive or local disk)
        ↓
Detect section headings (e.g. "Distributed Microservices PDF Notes")
        ↓
Extract numbered PDF links under each section
        ↓
Create one subfolder per section
        ↓
Download each PDF into its section folder
        ↓
Done!
```

---

## Input Options

You have **two ways** to provide the RTF file:

| Option | When to Use | Argument |
|--------|-------------|----------|
| **Google Drive URL** | RTF is on Google Drive | `--drive-url "URL"` |
| **Local file path** | RTF already downloaded to your disk | `--rtf-file "path/to/file.rtf"` |

---

## Do I Need Google API Setup?

**Only if the PDF files inside the RTF require a Google login to access.**

| Your Situation | API Setup Needed? | Mode to Use |
|----------------|-------------------|-------------|
| PDFs open in browser **without signing in** (public links) | ❌ No | `--mode public` (default) |
| PDFs require your **Google account** to open | ✅ Yes | `--mode api` |

**Start with `--mode public`. If files fail, switch to `--mode api`.**

---

## Quick Start

### Step 1 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2 — Run

#### Using Google Drive URL (RTF on Drive)
```bash
python simple_downloader.py --drive-url "https://drive.google.com/file/d/YOUR_FILE_ID/view"
```

#### Using local RTF file (already on your disk)
```bash
python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf"
```

PDFs are saved to `DownloadedFiles/` by default, organized into subfolders.

---

## All Commands

```bash
# RTF on Google Drive — public PDFs (no setup needed)
python simple_downloader.py --drive-url "URL"

# RTF on Google Drive — private PDFs (requires credentials.json)
python simple_downloader.py --drive-url "URL" --mode api

# Local RTF file — public PDFs (no setup needed)
python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf"

# Local RTF file — private PDFs
python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf" --mode api

# Custom destination folder
python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf" --destination "C:\MyPDFs"

# Google Drive URL with custom destination
python simple_downloader.py --drive-url "URL" --destination "C:\MyPDFs"
```

---

## Output Folder Structure

Based on the section headings in your RTF file, the output looks like:

```
DownloadedFiles/
├── Distributed Microservices PDF Notes/
│   ├── 1. RestTemplate.pdf
│   ├── 2. RestClient.pdf
│   ├── 3. FeignClient.pdf
│   └── ...
│
├── Event Driven Architecture/
│   ├── 1. What is EDA.pdf
│   ├── 2-6. Kafka Architecture (Part1-Part5).pdf
│   └── ...
│
├── JUnit5 PDF Notes link/
│   ├── 1. Unit Test Introduction.pdf
│   └── ...
│
├── LLD PDF Notes link/
│   ├── 2. Strategy pattern.pdf
│   └── ...
│
├── Spring Boot PDF Notes Link/
│   ├── 1. Introduction.pdf
│   └── ...
│
└── JAVA PDF Notes Link/
    ├── 1. OOPs Concept.pdf
    └── ...
```

---

## Expected Console Output

```
============================================================
  PDF Downloader Agent  |  mode: PUBLIC
============================================================

📂 Using local RTF file: DownloadedFiles/downloaded.rtf

🔗 Step 2: Extracting PDF links from RTF...
✓ Found 152 PDF links across 6 sections:
   📁 Distributed Microservices PDF Notes  (23 files)
   📁 Event Driven Architecture  (16 files)
   📁 JUnit5 PDF Notes link  (18 files)
   📁 LLD PDF Notes link  (43 files)
   📁 Spring Boot PDF Notes Link  (43 files)
   📁 JAVA PDF Notes Link  (49 files)

⬇  Step 3: Downloading PDFs...

  ✓ Distributed Microservices PDF Notes/1. RestTemplate.pdf
  ✓ Distributed Microservices PDF Notes/2. RestClient.pdf
  ✓ Event Driven Architecture/1. What is EDA.pdf
  ...

============================================================
  ✓ Download Complete!
============================================================
  Total     : 152
  Successful: 152
  Failed    : 0
  Saved to  : C:\...\DownloadedFiles
```

---

## Google API Setup (Only for --mode api)

You only need this if the PDFs require your Google account to access.

**The credentials are for YOUR Google account — not the file owner's.**
As long as the file is shared with you, the script accesses it using your login.

### Step 1 — Go to Google Cloud Console
- Open https://console.cloud.google.com/
- Create a new project (e.g. "PDF Downloader")

### Step 2 — Enable Google Drive API
- Go to **APIs & Services** → **Library**
- Search **Google Drive API** → Click **Enable**

### Step 3 — Create OAuth Credentials
- Go to **APIs & Services** → **Credentials**
- Click **Create Credentials** → **OAuth client ID**
- If prompted to configure consent screen:
  - User Type: **External**
  - App name: anything (e.g. "PDF Downloader")
  - Fill in your email → Click through all screens
- Application type: **Desktop app** → Click **Create**

### Step 4 — Download credentials.json
- Click the **download** button (⬇) next to your OAuth client
- Rename it to `credentials.json`
- Save to: `pdf-downloader-agent-from-gdrive/credentials/credentials.json`

### Step 5 — First Run (One-Time Browser Login)
```bash
python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf" --mode api
```
- Browser opens automatically
- Sign in to your Google account → Click **Allow**
- Token saved to `credentials/token.json`

**Future runs will not open the browser again.**

---

## Project Structure

```
pdf-downloader-agent-from-gdrive/
│
├── simple_downloader.py          ← Main script (run this)
├── requirements.txt              ← Python dependencies
│
├── credentials/                  ← Auto-created
│   ├── credentials.json          ← You add this (API mode only)
│   └── token.json                ← Auto-generated after first login
│
├── DownloadedFiles/              ← Downloaded PDFs (auto-created)
│   ├── downloaded.rtf            ← RTF file (if downloaded from Drive)
│   ├── Distributed Microservices PDF Notes/
│   ├── Event Driven Architecture/
│   ├── JUnit5 PDF Notes link/
│   └── ...
│
└── README.md
```

---

## Troubleshooting

### "No module named striprtf" or similar
```bash
pip install -r requirements.txt
```

### "Must provide --drive-url or --rtf-file"
You need to specify an input source:
```bash
# Use local RTF
python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf"

# Or use Drive URL
python simple_downloader.py --drive-url "YOUR_URL"
```

### "RTF file not found"
- Check the path is correct
- The default downloaded RTF is at: `DownloadedFiles/downloaded.rtf`

### "credentials.json not found"
- You are using `--mode api` but credentials are missing
- Follow **Google API Setup** section above

### Some PDFs failed to download
- If using `--mode public`, some PDFs may be private
- Switch to `--mode api`:
  ```bash
  python simple_downloader.py --rtf-file "DownloadedFiles/downloaded.rtf" --mode api
  ```

### "Permission denied" or "403 Forbidden"
- `--mode public`: file is not publicly shared
- `--mode api`: your Google account has no access to that file
- Ask the file owner to share it with your email

### "No PDF links found in RTF"
- Verify the RTF contains actual hyperlinks (not plain text)
- Links must be in format: `https://drive.google.com/file/d/...`

### Large files show a virus scan warning page
- Handled automatically by the script
- If it still fails, try `--mode api`

---

## Features

- ✅ Read RTF from Google Drive URL or local file path
- ✅ Works without any setup for publicly shared PDFs
- ✅ Supports private PDFs via Google OAuth login
- ✅ Groups PDFs into subfolders by section heading from RTF
- ✅ Preserves numbered names (e.g. `1. RestTemplate.pdf`)
- ✅ Downloads 5 files in parallel
- ✅ Automatic retry on failure (3 attempts)
- ✅ Validates each file is a real PDF
- ✅ Handles Google Drive large-file confirmation pages
- ✅ Works on Windows, Mac, and Linux

---

## Dependencies

```
google-api-python-client   Google Drive API (--mode api only)
google-auth-oauthlib       OAuth login      (--mode api only)
google-auth-httplib2       Auth transport   (--mode api only)
httpx                      HTTP downloads
striprtf                   RTF parsing
rich                       Console output
loguru                     Logging
```

```bash
pip install -r requirements.txt
```

---

## Security Notes

- `credentials.json` and `token.json` are stored **locally only**
- Script requests **read-only** access to Google Drive
- No data is sent anywhere except Google Drive API
- Add `credentials/` to `.gitignore` if using version control
