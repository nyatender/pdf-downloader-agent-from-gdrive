# PDF Downloader Agent - Quick Start (5 Minutes)

## ⚡ Fast Setup

### 1. Install Python
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Get Google Drive Credentials
1. Go to https://console.cloud.google.com/
2. Create project → Enable Google Drive API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download JSON file → Save as `credentials/credentials.json`

### 3. Run It!
```bash
python app/main.py --drive-url "YOUR_GOOGLE_DRIVE_RTF_URL"
```

**That's it!** PDFs download to `downloads/` folder.

---

## 🎯 Common Commands

| Task | Command |
|------|---------|
| **Download PDFs** | `python app/main.py --drive-url "URL"` |
| **Resume download** | `python app/main.py --drive-url "URL" --resume` |
| **Retry failed** | `python app/main.py --drive-url "URL" --retry-failed` |
| **View report** | `python app/main.py --report-only` |
| **Custom folder** | `python app/main.py --drive-url "URL" --destination "C:\MyPDFs"` |
| **Debug mode** | `python app/main.py --drive-url "URL" --verbose` |

---

## 🚀 Done!

That's the complete agent! No more steps needed.

**Files created:**
- ✅ Google Drive integration
- ✅ RTF link extraction  
- ✅ PDF downloader with retry logic
- ✅ Download tracking database
- ✅ Main orchestrator agent
- ✅ Command-line interface

**Ready to use immediately!**
