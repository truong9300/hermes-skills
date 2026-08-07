# Android Delivery — Bulk Clip Download for CapCut

On Android 13+ (Scoped Storage), CapCut cannot access `Downloads/` or Termux private directories. The only reliably accessible path for **video files** is `/storage/emulated/0/Movies/`. Audio files (.ogg, .mp3) written from Termux will fail with "Operation not permitted" in Movies/. They must be delivered via Downloads or Telegram.

## Working Delivery Path

### 1. Create per-video folder
```bash
mkdir -p /storage/emulated/0/Movies/australia-channel-clips/video2/
```

### 2. Download clips in parallel batches (4 concurrent curl)
```bash
cd /storage/emulated/0/Movies/australia-channel-clips/video2/

# Batch 1: scenes 1-4
curl -sL "URL_1" -o v2-scene-01.mp4 &
curl -sL "URL_2" -o v2-scene-02.mp4 &
curl -sL "URL_3" -o v2-scene-03.mp4 &
curl -sL "URL_4" -o v2-scene-04.mp4 &
wait

# Continue for remaining scenes in batches of 4...
```

### 3. Convert TTS OGG to MP3 (for CapCut compatibility)
```bash
ffmpeg -y -i /path/to/tts.ogg /path/to/tts.mp3
```

### 4. Deliver TTS MP3 separately
Since audio files can't be written to Movies/ from Termux, either:
- **Option A:** Deliver via Telegram as MEDIA: (user downloads from chat)
- **Option B:** Copy to Downloads/ (visible from Files app, import via CapCut's system file picker)
- **Option C:** Convert and write to Movies/ using ffmpeg in a single pipe (avoiding cp):

```bash
# Writes mp3 directly to Movies/ — ffmpeg handles the IO differently than cp
ffmpeg -y -i /path/to/tts.ogg /storage/emulated/0/Movies/australia-channel-clips/video2/tts.mp3
```
Note: This may still fail. If so, fall back to Option A or B.

## What the User Sees

After delivery, the user opens CapCut → New Project → navigates to:
```
Movies/australia-channel-clips/video2/
```
All .mp4 files are visible and importable. TTS .mp3 must be imported separately from Downloads or from the Telegram chat where it was sent.

## Script Pattern for Bulk Download (Shell)

Use `terminal(background=true, notify_on_complete=true)` to run the download asynchronously:

```python
terminal(
    command="""# Download script with 4-way parallel batches
mkdir -p /storage/emulated/0/Movies/.../videoN/
cd /storage/emulated/0/Movies/.../videoN/
curl -sL "url1" -o scene-01.mp4 &
curl -sL "url2" -o scene-02.mp4 &
curl -sL "url3" -o scene-03.mp4 &
curl -sL "url4" -o scene-04.mp4 &
wait
# ... repeat for all batches ...
echo "Done: $(ls *.mp4 | wc -l) clips"
""",
    background=True,
    notify_on_complete=True,
    timeout=300
)
```

## Known Restrictions

| Operation | Android 13+ | Workaround |
|-----------|:-----------:|------------|
| Write .mp4 to Movies/ | ✅ Works | Direct curl |
| Write .ogg to Movies/ | ❌ Denied | Convert to mp3 first |
| Write .mp3 to Movies/ via `cp` | ❌ Denied | Try ffmpeg direct write or deliver via Telegram |
| Write .mp3 to Downloads/ | ✅ Works | System file picker in CapCut |
| `termux-share` | Need Termux:API companion app installed | Installed via `pkg install termux-api` + F-Droid/Play Store app |
