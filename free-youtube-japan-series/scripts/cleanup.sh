#!/data/data/com.termux/files/usr/bin/bash
# cleanup.sh — Xóa raw stock clips + test artifacts, giữ lại final videos
# Usage: bash scripts/cleanup.sh [--keep-last N]
#   --keep-last N: keep only the N most recent episode folders in stock-v2/

set -e
BASE="/data/data/com.termux/files/home/japan-channel"

echo "🧹 Cleaning up..."

# 1. Raw stock clips (largest space hog)
if [ -d "$BASE/stock-v2" ]; then
    for d in "$BASE/stock-v2"/v[0-9]*/; do
        [ -d "$d" ] || continue
        rm -rf "$d"
        echo "  ✂ Removed: $(basename "$d")"
    done
    echo "  ✅ stock-v2/ raw clips deleted"
fi

# 2. Temp ffmpeg files
rm -rf "$BASE/../_tmp" 2>/dev/null || true
echo "  ✅ Temp files cleaned"

# 3. Review frames
rm -rf "$BASE/_frames" 2>/dev/null || true
echo "  ✅ _frames/ deleted"

# 4. Test sleep videos (keep production ones)
rm -f "$BASE/hidden-japan-sleep-16x9.mp4"
rm -f "$BASE/hidden-japan-sleep-ten-min.mp4"
echo "  ✅ Test sleep videos deleted"

# 5. Audio temp splits (keep main .ogg)
rm -f "$BASE/audio/p1.txt" "$BASE/audio/p2.txt" 2>/dev/null || true
echo "  ✅ Temp audio artifacts deleted"

echo ""
echo "📊 Cleanup complete!"
du -sh "$BASE/"
