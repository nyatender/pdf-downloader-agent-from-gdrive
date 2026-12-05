#!/bin/bash
# PDF Downloader Agent - Linux/Mac Bash Script

echo ""
echo "===================================="
echo "   PDF Downloader Agent"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python from https://www.python.org/downloads/"
    exit 1
fi

# Check if credentials exist
if [ ! -f "credentials/credentials.json" ]; then
    echo ""
    echo "WARNING: credentials/credentials.json not found!"
    echo "Please follow the SETUP_GUIDE.md to set up Google Drive API credentials."
    echo ""
    exit 1
fi

# Get parameters
DRIVE_URL=$1
DESTINATION=${2:-downloads}

if [ -z "$DRIVE_URL" ]; then
    echo ""
    echo "Usage: ./run.sh 'GOOGLE_DRIVE_URL' [DESTINATION_FOLDER]"
    echo ""
    echo "Example:"
    echo "./run.sh 'https://drive.google.com/file/d/YOUR_FILE_ID/view' 'downloads'"
    echo ""
    exit 1
fi

# Run the agent
echo "Running PDF Downloader Agent..."
echo "RTF URL: $DRIVE_URL"
echo "Destination: $DESTINATION"
echo ""

python3 app/main.py --drive-url "$DRIVE_URL" --destination "$DESTINATION"
