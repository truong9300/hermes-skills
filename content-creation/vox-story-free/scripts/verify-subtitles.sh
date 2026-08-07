#!/bin/bash
# verify-subtitles.sh — Kiểm tra trước khi upload: SRT vs ASS
# Usage: bash verify-subtitles.sh <project_slug>

SLUG=$1
if [ -z "$SLUG" ]; then
    echo "Usage: $0 <project_slug>"
    exit 1
fi

VOX="/root/vox-story/projects/$SLUG"
echo "=== Subtitle Check for $SLUG ==="

# Check both files exist
if [ -f "$VOX/out/subs.srt" ]; then
    echo "❌ SRT EXISTS: $VOX/out/subs.srt ($(wc -c < "$VOX/out/subs.srt") bytes)"
    echo "   → Xoá ngay: rm -f $VOX/out/subs.srt"
    HAS_SRT=true
else
    echo "✅ No SRT"
    HAS_SRT=false
fi

if [ -f "$VOX/out/subs.ass" ]; then
    echo "✅ ASS exists: $VOX/out/subs.ass ($(wc -c < "$VOX/out/subs.ass") bytes)"
    HAS_ASS=true
else
    echo "❌ No ASS — run karaoke first"
    HAS_ASS=false
fi

# Check for leading commas in ASS dialogue lines
if [ "$HAS_ASS" = true ]; then
    # Use python to safely parse and check leading punctuation
    LEADING=$(python3 -c "
import re
with open('$VOX/out/subs.ass') as f:
    for l in f:
        if l.startswith('Dialogue:'):
            # Extract text after last comma
            parts = l.strip().split(',')
            if len(parts) >= 10:
                text = ','.join(parts[9:])
                if text and text[0] in '.,!?;:\"'\"'\'':
                    print(l.strip()[:80])
    " 2>/dev/null | wc -l)
    if [ "$LEADING" -gt 0 ]; then
        echo "⚠️  $LEADING cues with leading punctuation — fix karaoke.py _dialogue()"
    fi
fi

# Check font + size + color
if [ "$HAS_ASS" = true ]; then
    STYLE=$(grep 'Style: Kara' "$VOX/out/subs.ass")
    FONT=$(echo "$STYLE" | awk -F, '{print $2}')
    SIZE=$(echo "$STYLE" | awk -F, '{print $3}')
    SEC_COLOR=$(echo "$STYLE" | awk -F, '{print $5}')
    echo "Font: $FONT, Size: $SIZE"
    if [ "$SIZE" -lt 36 ]; then
        echo "⚠️  Font size $SIZE < 36 — set size=48"
    fi
    if [ "$SEC_COLOR" = "&H00FFFFFF" ]; then
        echo "⚠️  base_color=WHITE — user will see 2 colors (white+gold)"
        echo "   → Set base_color=#000000 in config"
    fi
fi

# Check final.mp4 streams
if [ -f "$VOX/out/final.mp4" ]; then
    echo "---"
    echo "Final MP4 streams:"
    ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$VOX/out/final.mp4" 2>/dev/null | sort -u
fi

echo "==="
if [ "$HAS_SRT" = true ]; then
    echo "⚠️  WARNING: Still has SRT — will cause 2 subtitle issue!"
    exit 1
fi
echo "✅ Ready for upload"
