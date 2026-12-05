# PDF Downloader Agent - Complete Setup Guide

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
cd pdf-downloader-agent-from-gdrive-from-gdrive
pip install -r requirements.txt
playwright install chromium
```

### Step 2: Setup Google Drive Credentials
1. Go to https://console.cloud.google.com/
2. Create a new project
3. Enable Google Drive API
4. Create OAuth 2.0 credentials (Desktop application)
5. Download the JSON file
6. Save it as: `credentials/credentials.json`

### Step 3: Run the Agent
```bash
python simple_downloader.py --drive-url "YOUR_GOOGLE_DRIVE_RTF_URL"
```

**That's it!** PDFs will download to `downloads/` folder.

---

## 📋 Project Structure

```
pdf-downloader-agent-from-gdrive-from-gdrive/
├── simple_downloader.py          ← Use this! One-file solution
├── requirements.txt              ← Dependencies
├── run.bat                        ← Windows launcher
├── run.sh                         ← Linux/Mac launcher
│
├── app/                           ← Full modular version (optional)
│   ├── main.py
│   ├── config.py
│   ├── agents/
│   │   └── download_orchestrator.py
│   ├── tools/
│   │   ├── google_drive_tool.py
│   │   ├── rtf_parser_tool.py
│   │   └── pdf_downloader_tool.py
│   └── persistence/
│       └── download_tracker.py
│
├── credentials/                  ← Your Google credentials
│   └── credentials.json          ← Download from Google Cloud Console
│
├── downloads/                    ← Downloaded PDFs (auto-created)
├── logs/                         ← Logs (auto-created)
│
├── SIMPLE_README.md              ← 2-minute guide
├── QUICK_START.md                ← 5-minute guide
├── USAGE_EXAMPLES.md             ← Command examples
├── PROJECT_SUMMARY.md            ← Full overview
└── SETUP_GUIDE.md                ← This file
```

---

## ✅ Complete File Checklist

- [x] `simple_downloader.py` - Main script (all-in-one)
- [x] `requirements.txt` - Dependencies
- [x] `run.bat` - Windows launcher
- [x] `run.sh` - Linux/Mac launcher
- [x] `app/main.py` - Main entry point (modular)
- [x] `app/config.py` - Configuration
- [x] `app/agents/download_orchestrator.py` - Orchestrator
- [x] `app/tools/google_drive_tool.py` - Google Drive API
- [x] `app/tools/rtf_parser_tool.py` - RTF parser
- [x] `app/tools/pdf_downloader_tool.py` - PDF downloader
- [x] `app/persistence/download_tracker.py` - Database tracker
- [x] Documentation files

---

## 🎯 Usage

### Option 1: Simple Script (Recommended)
```bash
python simple_downloader.py --drive-url "URL"
```

### Option 2: Full Version with Modular Code
```bash
python app/main.py --drive-url "URL"
```

### Option 3: Windows Batch File
```bash
run.bat "https://drive.google.com/file/d/YOUR_ID/view"
```

### Option 4: Linux/Mac Shell
```bash
chmod +x run.sh
./run.sh 'https://drive.google.com/file/d/YOUR_ID/view'
```

---

## 🔐 Google Cloud Setup (Detailed Steps)

### 1. Create Project
- Go to https://console.cloud.google.com/
- Click "Select a project" → "NEW PROJECT"
- Name: "PDF Downloader"
- Click "Create"

### 2. Enable Google Drive API
- Go to "APIs & Services" → "Library"
- Search for "Google Drive API"
- Click it → Click "Enable"

### 3. Create OAuth Credentials
- Go to "APIs & Services" → "Credentials"
- Click "Create Credentials" → "OAuth client ID"
- If asked, configure OAuth consent screen:
  - User Type: "External"
  - App name: "PDF Downloader"
  - User support email: your email
  - Developer contact: your email
  - Save and continue through all screens
- Back to "Create Credentials" → "OAuth client ID"
- Application type: "Desktop application"
- Name: "PDF Downloader"
- Click "Create"

### 4. Download Credentials
- Click the download button (⬇️) next to your OAuth 2.0 Client ID
- It downloads `client_secret_*.json`
- Rename to `credentials.json`
- Move to: `pdf-downloader-agent-from-gdrive-from-gdrive/credentials/credentials.json`

---

## 🚀 First Run

The first time you run the script, a browser will open:

1. Sign in to your Google account
2. Click "Allow" to grant permissions
3. Browser will show "The authentication flow has completed"
4. Close the browser
5. Script continues automatically

Your token is saved in `credentials/token.json` for future runs.

---

## 📝 Usage Examples

### Basic Download
```bash
python simple_downloader.py --drive-url "https://drive.google.com/file/d/14ph-BiKPTVTUv_cOqXXXXXXXQDBNsA/view"
```

### Custom Destination
```bash
python simple_downloader.py --drive-url "URL" --destination "C:\MyPDFs"
```

### Full Version with Resume
```bash
python app/main.py --drive-url "URL" --resume
```

### Full Version Retry Failed
```bash
python app/main.py --drive-url "URL" --retry-failed
```

### Full Version Verbose
```bash
python app/main.py --drive-url "URL" --verbose
```

---

## 🐛 Troubleshooting

### "credentials.json not found"
**Solution:** Download credentials from Google Cloud Console and save to `credentials/credentials.json`

### "Permission denied" or "403 Forbidden"
**Solution:** 
- Ensure RTF file is shared with "Anyone with the link"
- Or share with the email of your Google Cloud project

### "No PDF links found"
**Solution:**
- Open RTF file in Google Drive and verify links are present
- Ensure they are actual hyperlinks (not plain text)
- Check if links are in format: `https://drive.google.com/file/d/...`

### "Module not found" (ImportError)
**Solution:**
```bash
pip install -r requirements.txt
playwright install chromium
```

### PDFs not downloading
**Solution:**
- Test links manually in browser
- Verify PDFs are accessible
- Run with `--verbose` flag for details:
  ```bash
  python app/main.py --drive-url "URL" --verbose
  ```

### "Invalid RTF file"
**Solution:**
- Verify file opens correctly in Google Drive
- Download and check file is actually RTF format
- Try with a different RTF file

---

## 📊 Output Example

```
============================================================
PDF Downloader Agent
============================================================

📥 Step 1: Downloading RTF file from Google Drive...
✓ RTF downloaded: Unlock_LLD_HLD.rtf

🔗 Step 2: Extracting PDF links...
✓ Found 18 PDF links

⬇ Step 3: Downloading PDFs...

  ✓ 1. RestTemplate.pdf
  ✓ 2. RestClient.pdf
  ✓ 3. FeignClient.pdf
  ✓ 4. ServiceDiscovery.pdf
  ✓ 5. Client Side Load Balancer.pdf
  ...

============================================================
✓ Download Complete!
============================================================
Total: 18 | Successful: 18 | Failed: 0
Saved to: C:\...\pdf-downloader-agent-from-gdrive-from-gdrive\downloads
```

---

## 💾 File Locations

| Item | Location |
|------|----------|
| Downloaded PDFs | `downloads/` |
| Logs | `logs/pdf_downloader.log` |
| Database | `downloads.db` |
| Google Credentials | `credentials/credentials.json` |
| Auth Token | `credentials/token.json` |

---

## ⚙️ Configuration

Edit `app/config.py` to customize:

```python
MAX_CONCURRENT_DOWNLOADS = 5    # Number of parallel downloads
CHUNK_SIZE = 1024 * 1024        # 1MB chunks
MAX_RETRIES = 3                 # Retry attempts
RETRY_DELAY = 2                 # Seconds between retries
REQUEST_TIMEOUT = 30            # HTTP timeout
LOG_LEVEL = "INFO"              # Logging level
```

---

## 🎓 Key Features

✅ **Google Drive Integration**
- OAuth 2.0 authentication
- Download RTF files
- Download PDFs directly from Drive

✅ **RTF Parsing**
- Extract hyperlinks
- Preserve context names (e.g., "1. RestTemplate")
- Handle multiple link formats

✅ **PDF Download**
- Direct HTTP download
- Google Drive API download
- Automatic retry on failure
- PDF validation

✅ **Tracking & Resume**
- SQLite database
- Track completed/failed
- Resume interrupted downloads
- Prevent duplicates

✅ **Performance**
- 5 concurrent downloads
- Parallel processing
- Real-time progress bar

✅ **Error Handling**
- Automatic retry (3 attempts)
- Detailed error logging
- Graceful failure handling

---

## 🔒 Security Notes

- **Credentials are stored locally only** - Never shared
- **No data sent to external services** - Only Google Drive API
- **HTTPS for all requests** - Secure communication
- **Token auto-refreshes** - Secure token management

---

## 📞 Support

If you encounter issues:

1. **Check SIMPLE_README.md** - Quick 2-minute guide
2. **Run with verbose mode** - See detailed logs:
   ```bash
   python app/main.py --drive-url "URL" --verbose
   ```
3. **Check logs** - View `logs/pdf_downloader.log`
4. **Review USAGE_EXAMPLES.md** - See 15+ examples

---

## 🎉 You're All Set!

You now have a complete PDF downloader agent ready to use!

**Next step:** Run `python simple_downloader.py --drive-url "YOUR_URL"`

Happy downloading! 🚀
