#!/bin/bash
# cleanup.sh — Dọn dẹp file tạm sau mỗi phiên làm video
# Usage: bash cleanup.sh [project_slug]

SLUG=${1:-all}
VOX="/root/vox-story"

echo "=== Vox-Story Cleanup ==="

# Disk check
DISK=$(df / | tail -1 | awk '{print $5}' | tr -d '%')
echo "Disk before: ${DISK}%"

if [ "$SLUG" = "all" ]; then
    # Xoá clips cache của tất cả project
    for d in "$VOX"/projects/*/; do
        name=$(basename "$d")
        echo "  Cleaning $name..."
        rm -f "$d/clips/"*.mp4
        rm -f "$d/out/"*.mp4
    done
else
    # Xoá 1 project cụ thể
    echo "  Cleaning $SLUG..."
    rm -f "$VOX/projects/$SLUG/clips/"*.mp4
    rm -f "$VOX/projects/$SLUG/out/"*.mp4
fi

# Xoá file tạm trên VPS
rm -f /root/source_hd.mp4 /root/source_tiny.mp4 /root/source_clip.mp4
rm -f /root/source_frames_*.png /root/*.txt /root/*.py 2>/dev/null

# Xoá Termux local
rm -rf /data/data/com.termux/files/home/youtube_work/*
rm -rf /data/data/com.termux/files/home/.hermes/cache/documents/*
rm -rf /data/data/com.termux/files/home/.hermes/cache/images/*
rm -rf /data/data/com.termux/files/home/.hermes/cache/web/*

# Disk after
DISK=$(df / | tail -1 | awk '{print $5}' | tr -d '%')
echo "Disk after: ${DISK}%"
echo "Done!"
