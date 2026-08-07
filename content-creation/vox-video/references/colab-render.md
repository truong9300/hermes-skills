# Google Colab Render Setup

## Why Colab
- 12GB RAM vs Termux's ~4GB — renders ~3-5x faster
- x86 CPU vs ARM — no Cairo byte-order issues
- Pre-installed ffmpeg
- No phone battery drain

## How to use
1. Upload `vox-video-colab.ipynb` to https://colab.research.google.com (File → Upload)
2. Edit the CONFIG cell: SCRIPT, PEXELS_QUERIES, SCENES
3. Run cells in order: Install → Config → Download → Render → Stitch

## Limitations
- 90-min inactivity timeout
- No background execution (close tab = lost progress)
- Edge TTS must download from Colab internet (works fine)
- Output video saved to Colab VM — must manually download

## Converting Termux scripts to Colab
- Remove `background=true` patterns
- Replace `surface.write_to_png(...)` — works same way
- ffmpeg commands work identically
- Use `!command` in notebook cells or `subprocess.run()` in Python
