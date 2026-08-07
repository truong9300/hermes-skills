#!/usr/bin/env bash
# upload-gdrive.sh — Upload file(s) to Google Drive via rclone
# Usage: bash upload-gdrive.sh <file.mp4> [remote_folder]

set -e
FILE="$1"
FOLDER="${2:-HiddenJapan}"
REMOTE="gdrive"

if [ -z "$FILE" ]; then
    echo "Usage: bash upload-gdrive.sh <file.mp4> [remote_folder]"
    echo ""
    echo "Before first run: rclone config"
    echo "  → n (new remote) → gdrive → Drive"
    echo "  → scope: 1 (drive.file) → Use auto config: n"
    echo "  → Copy URL → paste in Chrome → auth → paste code back"
    exit 1
fi

if [ ! -f "$FILE" ]; then
    echo "❌ File not found: $FILE"
    exit 1
fi

echo "📤 Uploading $(basename "$FILE") ($(du -h "$FILE" | cut -f1))..."
rclone copy "$FILE" "${REMOTE}:/${FOLDER}/" --progress -v
echo "✅ gdrive:/${FOLDER}/$(basename "$FILE")"
