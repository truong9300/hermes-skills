#!/usr/bin/env bash
# full-pipeline.sh — One-command: download images → gen TTS → assemble → upload
# Depends on: scripts/pexels_download.py, scripts/assemble.py, scripts/upload-gdrive.sh
#           + sleep-video/ subfolder for slideshow mode

set -e
PROJECT="${1:-.}"
PIPELINE="${2:-video}"  # "video" or "sleep"

if [ "$PIPELINE" = "sleep" ]; then
    echo "🎬 SLEEP VIDEO PIPELINE"
    echo "======================="
    SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
    (cd "$PROJECT" && python3 "$SCRIPT_DIR/make_sleep.py")
    echo "✅ Sleep video created"
else
    echo "🎬 VIDEO CLIP PIPELINE"
    echo "========================"
    SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
    echo "Step 1: Download stock clips..."
    (cd "$PROJECT/stock-v2" && python3 "$SCRIPT_DIR/pexels_download.py")
    
    echo "Step 2: Assemble video #2..."
    (cd "$PROJECT/stock-v2" && python3 "$SCRIPT_DIR/assemble.py" 2)
    
    echo "Step 3: Upload..."
    bash "$SCRIPT_DIR/upload-gdrive.sh" "$PROJECT/video-02-aokigahara.mp4"
fi
echo "🎉 DONE"
