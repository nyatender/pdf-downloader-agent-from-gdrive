# Quick Start - PDF Downloader Agent

## 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Add Google Drive Credentials
- Download `credentials.json` from Google Cloud Console
- Save to: `credentials/credentials.json`

### 3. Run the Agent
```bash
python app/main.py --drive-url "https://drive.google.com/file/d/YOUR_FILE_ID/view"
```

**That's it!** PDFs will be downloaded to `downloads/` folder.

---

## Common Commands

### Download with custom folder
```bash
python app/main.py --drive-url "URL" --destination "C:\MyPDFs"
```

### Resume interrupted download
```bash
python app/main.py --drive-url "URL" --resume
```

### Retry failed downloads
```bash
python app/main.py --drive-url "URL" --retry-failed
```

### View report
```bash
python app/main.py --report-only
```

### Verbose logging
```bash
python app/main.py --drive-url "URL" --verbose
```

---

## Windows Users

**Double-click `run.bat`** and enter your RTF file URL when prompted!

---

## Features

✅ Download RTF from Google Drive
✅ Extract PDF links from RTF
✅ Download PDFs with proper filenames
✅ Resume interrupted downloads
✅ Retry failed downloads
✅ Progress tracking
✅ Detailed logging
✅ Automatic duplicate prevention

---

## Workflow

```
1. Download RTF file from Google Drive
   ↓
2. Extract PDF links from RTF
   ↓
3. Download each PDF to destination folder
   ↓
4. Generate report
```

---

## Full Setup Guide

See `SETUP_GUIDE.md` for detailed instructions including:
- Google Drive API setup
- Troubleshooting
- Advanced configuration

---

## Need Help?

Check logs at: `logs/pdf_downloader.log`

Run with `--verbose` for detailed output:
```bash
python app/main.py --drive-url "URL" --verbose
```

Enjoy! 🎉
