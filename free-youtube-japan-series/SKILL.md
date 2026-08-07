---
name: free-youtube-japan-series
description: "Production pipeline for a faceless YouTube documentary series about Japan (Hidden Japan / 隠された日本), built entirely on FREE resources: edge-tts for Japanese narration, Pexels free stock video via API for B-roll, ffmpeg for assembly, and an OpenAI-compatible free LLM router. Zero paid API cost. Use when building/narrating/assembling stock-footage YouTube videos, especially Japanese-language niche content, with no budget."
version: 1.9.0
author: Quan Vu
license: MIT
platforms: [linux, macos, android-termux]
metadata:
  hermes:
    tags: [youtube, faceless, documentary, japanese, tts, stock-video, pexels, ffmpeg, free, automation]
    homepage: https://github.com/truong9300/youtube-niches
---

# Free YouTube Japan Series Pipeline

Produce a faceless YouTube documentary series ("Hidden Japan" / 隠された日本) using **100% free resources**. No paid TTS, no paid video gen, no paid LLM.

## ⚠️ Cost rules (MANDATORY)

User policy: **NO paid services unless explicitly authorized.** The entire pipeline MUST default to free tiers.

| ❌ Don't use | ✅ Use instead | Why |
|-------------|---------------|-----|
| OpenAI TTS | edge-tts | $12.60/M vs $0 |
| FAL/PixVerse/LTX AI gen | Pexels stock video | $0.0053–0.0017/clip vs $0 |
| Nous Portal LLM | Router (Gemini/Groq free) | Credits drain fast |
| Flux AI images | Pexels photos | $0.01/img vs $0 |

**Before** any paid service: ask the user. "Anh có muốn dùng $X cho việc này không?" If unsure, default to free.

**Nous Portal balance:** Track remaining credits. A $10 top-up burns fast — 4 PixVerse clips + overhead cost ~$1. **Do not estimate the balance yourself** — user has **corrected your estimate 3 times** across different sessions. Every estimate was off by $0.90–$2.60. The correct answer is: \"Anh vào **portal.nousresearch.com** → Usage để xem chính xác nhé.\" If the user volunteers the balance, save it to memory immediately (e.g. \"$6.37\") but do not use it as a basis for future projections without reconfirming.

**Honesty principle:** When asked about cost, be accurate and conservative. If you don't know the exact balance, say so. Do not make up numbers or give approximate figures as fact — the user tracks closely and will call out discrepancies.

## Pipeline structure (inspired by OpenMontage 37.9K ⭐)

Pipeline chia làm 5 stage, mỗi stage có skill riêng:

```
Stage 1: IDEA      → Anh + em brainstorm chủ đề, viết brief
Stage 2: SCENE     → Em chia script thành scenes + search queries
Stage 3: ASSETS    → Pexels downloader + TTS gen + music
Stage 4: EDIT      → ffmpeg assembly (concat, mix, text overlay)
Stage 5: PUBLISH   → Thumbnail, info, upload YouTube/GDrive
```

### Stage 1 — IDEA (brief)

**Input:** Chủ đề từ user  
**Output:** Brief 1 câu + tone + duration + music plan  

Ví dụ:
```json
{
  "topic": "Aokigahara Forest",
  "theme_question": "What secrets does Japan's Sea of Trees hold?",
  "tone": "calm-mysterious",
  "duration_seconds": 95,
  "narration": true,
  "music": "japanese-ambient",
  "tags": ["japan", "forest", "documentary"]
}
```

### Stage 2 — SCENE (scene plan)

**Input:** Brief  
**Output:** Scene list với search queries cho từng scene  

Ví dụ:
```json
{
  "scenes": [
    {"id": 1, "description": "Aerial forest canopy", "query": "aokigahara forest aerial", "duration": 20},
    {"id": 2, "description": "Moss on volcanic rock", "query": "japanese forest moss volcanic", "duration": 25},
    {"id": 3, "description": "Tree roots detail", "query": "dense forest tree roots japan", "duration": 20},
    {"id": 4, "description": "Sunlight through trees", "query": "sunlight through forest trees japan", "duration": 30}
  ]
}
```

### Stage 3 — ASSETS (asset manifest)

**Input:** Scene plan  
**Output:** Downloaded clips + TTS + music  

Tools:
- `pexels_download.py` — tải stock video miễn phí
- `edge-tts` — gen voice (free)
- `pixabay_music / tunetank` — background music (free)

### Stage 4 — EDIT (edit decisions)

**Input:** Assets  
**Output:** Final video  

Tools:
- `ffmpeg concat` — ghép clips
- `ffmpeg amix` — mix voice + music
- `ffmpeg drawtext` — text overlay, snow effect
- `ffmpeg scale/pad` — chuẩn hóa 1080p

### Stage 5 — PUBLISH (publish)

**Input:** Final video  
**Output:** Video trên YouTube/GDrive  

Tools:
- `yt_upload.py` — upload YouTube (OAuth 1 lần)
- `rclone` — upload Google Drive
- Thumbnail extract + text overlay

## What this does

1. **Script** — written/translated to Japanese (or any language) by a free LLM.
2. **Narration (TTS)** — `edge-tts` ja-JP-NanamiNeural (free, no API key).
3. **B-roll footage** — downloaded free from Pexels via their API (license = free for commercial use, no attribution required).
4. **Assembly** — `ffmpeg` concatenates + slow-motions clips to match narration length.
5. **LLM router** (optional) — OpenAI-compatible proxy that rotates free models (Gemini/Groq/DeepSeek) so the agent itself runs free.

## Why free

| Component | Paid alt | Free choice | Cost |
|-----------|-----------|-------------|------|
| Narration | OpenAI TTS ($15/1M chars) | edge-tts Nanami | $0 |
| Footage | PixVerse V6 ($0.0053/s) LTX 2.3 ($0.0017/s) | Pexels stock API | $0 |
| LLM | Nous Portal credits | Gemini 2.5 Flash free | $0 |

## Optional AI video gen (PixVerse / LTX via Nous Portal)

If you top up Nous Portal credit, you can generate AI video clips through the same gateway. Prices through the portal (as of July 2026):

| Model | Per clip (10s 720p) | $10 budget |
|-------|:-------------------:|:----------:|
| **LTX 2.3** text-to-video | $0.0017 | **~5,880 clips** |
| **PixVerse V6** text-to-video | $0.0053 | **~1,886 clips** |
| Seedance 2.0 | $0.0147 | ~680 clips |
| Kling 3.0 4K | $0.441 | ~22 clips |

Switch the gateway on:
```bash
hermes config set video_gen.use_gateway true
hermes config set video_gen.model fal-ai/ltx-2.3-22b/text-to-video
```

Then generate clips via the `video_generate` tool. **Clips are downloaded from temporary FAL URLs** — download them immediately to local files with Python `urllib.request.urlretrieve()` (see pitfall below).

The gateway caches the model at session start — if it picks PixVerse instead of LTX, just note the price difference is marginal and continue.

### Colab Free GPU alternative

For **zero-cost** AI video clips (T4 GPU, no credit burn), use Google Colab instead of the Nous Portal gateway:

1. Open [colab.research.google.com](https://colab.research.google.com), set Runtime → T4 GPU
2. Run the notebook in `references/colab-video-gen.md`
3. Generates LTX-Video clips (512×768, 3-5s each)

Good for specific shots Pexels stock can't cover. Not a replacement for Pexels (slower, lower res), but useful when you need a particular motion or scene. Session limit: ~12h on free tier.

## Prerequisites

- Python 3.10+, `pip install edge-tts`
- `ffmpeg` with libx264 (Termux: `pkg install ffmpeg`)
- A **Pexels API key** (free, 1 min): https://www.pexels.com/api/
- A **Gemini API key** (free) for the LLM router: https://aistudio.google.com/apikey

## Pipeline (numbered steps)

### Step 1 — Write/translate the script
Write the narration in the target language. For Japanese documentary tone, keep sentences short and use `。` punctuation. Save as `tts-video-NN-jp.txt`.

Example (video #2 Aokigahara):
```
富士山の麓に、あまりに密で静かなためコンパスが効かなくなる森があります。
ようこそ、青木ヶ原樹海へ——日本の「樹の海」です。
```

### Step 2 — Generate Japanese TTS (free)
```bash
cd <project>/audio
python3 -c "
import asyncio, edge_tts
text = open('../tts-video-02-jp.txt', encoding='utf-8').read()
async def gen():
    tts = edge_tts.Communicate(text, 'ja-JP-NanamiNeural', rate='-10%')
    await tts.save('tts-video-02-jp.ogg')
asyncio.run(gen())
print('done')
"
```
- Voice `ja-JP-NanamiNeural` = best free Japanese. `rate='-10%'` slows it slightly for documentary feel.
- If text is long (>1000 chars) and times out, split at a `。` boundary into two halves and merge later with ffmpeg.

### Step 3 — Download free stock footage (Pexels)
Use `scripts/pexels_download.py` (copy into project). Set `API_KEY` in the script or via env.
```bash
export PEXELS_API_KEY="your_key"
python3 pexels_download.py
```
It downloads ~4 HD clips per video into `stock-v2/vN_name/`. Skips files >200MB to avoid huge 4K/8K clips.

**License note (important for handoff):** Pexels license = free for commercial use, no attribution required, modification allowed. Safe for YouTube monetization. Do NOT sell unaltered clips or imply endorsement.

### Step 4 — Assemble video
Use `scripts/assemble.py <num>`:
```bash
python3 assemble.py 2   # builds video-02-aokigahara.mp4
```
The script:
1. Reads TTS duration (target length).
2. Picks stock clips, loops them to cover target.
3. Concats + scales to 1080p (pad to avoid aspect distortion).
4. Applies 1.5x slow-mo to stretch footage.
5. Muxes with the TTS audio (`-shortest` so it ends on narration).

Run in background — encoding is slow on ARM/Termux (~0.2x realtime for 4K→1080p).

#### Storage cleanup

After a video is assembled and verified, the raw Pexels stock clips can be deleted:

```bash
# From ~1.3GB → ~100MB (keeps only final videos + scripts + audio)
rm -rf stock-v2/vN_name/    # raw downloaded clips
rm -f  _frames/             # review-frame extracts
rm -f  hidden-japan-sleep-*-test.mp4  # test artifacts
rm -rf ~/_tmp/              # temp ffmpeg files
```

The skill ships with a convenience script (`scripts/cleanup.sh`):
```bash
bash scripts/cleanup.sh [--keep-last N]
```

This is safe because the final `.mp4` outputs are standalone (they embed their own audio stream). You can always re-download from Pexels later using the same query.

### How to avoid storage surprises
- Pexels clips in 8K (7680×4320) are HUGE — a single 8K clip can be 848MB. The download script skips >200MB by default.
- After assembly, the biggest items are `stock-v2/` (raw clips), `_frames/` (review extracts), and test output files.
- On a 32GB phone, 3-4 episodes of raw clips fill 2-4GB. Cleanup after each batch.

### Step 6 (optional) — Free LLM router

Two options:

1. **9Router** ⭐ — highly recommended, 445+ models from 57 providers, smart fallback.
   See `references/llm-routers.md` for full Termux setup, API key config, and Hermes integration.

2. **Built-in router** (`scripts/router.py`) — simpler, runs on Termux, supports Gemini + Groq + DeepSeek.

### Step 6 (optional) — Auto-upload to Google Drive

After a video is assembled, push it to Google Drive with rclone (free, no storage limit for your own account):

```bash
# Setup (one time):
pkg install rclone      # Termux
rclone config           # → n (new) → gdrive → Drive → scope: 1 → Use auto config: n
                        # → Copy URL → Chrome → auth → paste code back

# Upload a single file:
bash scripts/upload-gdrive.sh video-02-aokigahara.mp4

# Upload to a custom folder:
bash scripts/upload-gdrive.sh output.mp4 "HiddenJapan/Season1"
```

To run the **full pipeline** (Pexels download → assemble → upload) in one command:
```bash
bash scripts/full-pipeline.sh
```

**Caveat:** rclone OAuth needs a browser once. On Termux, run `rclone config` and follow the URL prompt — the auth page opens in your mobile browser.
### Step 7 (optional) — Auto-upload to YouTube

After a video is assembled, upload it directly to YouTube **without leaving Termux**.
Requires a one-time OAuth setup (3 minutes).

#### One-time OAuth setup

1. Visit [console.cloud.google.com](https://console.cloud.google.com/) on your phone browser.
2. **Create a project** → **APIs & Services** → **Library** → search **YouTube Data API v3** → **Enable**.
3. **Credentials** → **Create Credentials** → **OAuth client ID** → Application type **Desktop app** → **Create**.
4. **Download JSON** → rename to `yt_creds.json` → copy to Termux:
   ```bash
   cp /storage/emulated/0/Download/yt_creds.json ~/.hermes/
   ```
5. Run the setup script:
   ```bash
   python3 scripts/yt_setup.py
   ```
   → Copy the printed URL → open in Chrome → sign in to Google → paste the auth code back.

6. A token file is saved at `~/.hermes/yt_token.pickle` — subsequent runs skip the browser step.

#### Upload a video

```bash
python3 scripts/yt_upload.py video-05-sakura.mp4 \
  "Hidden Japan — Sakura" \
  "Japanese cherry blossoms documentary #japan #sakura"
```

The script uses resumable upload (handles interruptions) and defaults to **public** visibility.
Change to `unlisted` or `private` by editing the `privacy` parameter in `yt_upload.py`.

#### Dependencies

```bash
pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
```

Sources for these scripts: `scripts/yt_upload.py`, `scripts/yt_setup.py`.

## Pitfalls

- **ffmpeg failure after mv** — if ffmpeg fails (exit code ≠ 0), the output file is corrupt. But a `mv` that follows a failed encode still runs, overwriting the valid previous file with garbage. Always check the ffmpeg exit code (`$?`) before moving: `ffmpeg ... && mv clean.mp4 final.mp4 || echo 'FAILED — aborting'`.

- **edge-tts needs network** — it is a Microsoft cloud API, not local. Works on Termux with internet.
- **rclone OAuth on Termux** — set `Use auto config: n` in the wizard. rclone prints a URL; copy it, open in Chrome (phone browser), sign in to Google, copy the auth code, paste it back into the Termux prompt. This is a one-time setup.
- **FAL-generated video URLs are temporary** — the `video_generate` tool returns `https://v3b.fal.media/files/...` links that expire. Download them immediately within the same conversation turn. Use Python `urllib.request.urlretrieve(url, local_path)` inside a script — do NOT use shell `&` backgrounding (the tool rejects it) and do NOT use `curl -o file.mp4 &` in foreground mode (Hermes blocks it). Save to a project subdirectory immediately.
- **ffmpeg concat of mixed framerates** — force `-vsync cfr` and `-r 30` on final output or duration metadata breaks (shows 35000s). Re-encode if needed:
  ```bash
  ffmpeg -y -i broken.mp4 -r 30 -vsync cfr -c:v libx264 -crf 23 -c:a aac fixed.mp4
  ```
- **Slow-mo 1.5x may not be enough** — if narration is 95s and you have 4×10s clips, loop them and/or raise slow-mo factor.
- **Gemini free tier has no `system` role** — the router maps system→user.
- **Pexels query drift (topic mismatch)** — broad queries return generic results. `'mount fuji forest'` returned lake/Kawaguchi shots, NOT the dense Aokigahara "Sea of Trees" the script described. Use specific on-topic queries: `'aokigahara forest japan'`, `'japanese dense forest moss'`, `'japanese ice cave'`. Always spot-check downloaded clips before assembly (see Review technique below). Verified queries per episode: `references/pexels-queries.md`.
- **Verify provider pricing before quoting** — subsidized gateway prices (e.g. Nous Portal ~$0.0053/clip) differ wildly from raw FAL list prices ($0.045–0.06/s for PixVerse/LTX). Never state a per-clip cost as fact without checking the live provider price page; the user will catch it.
- **Review video before declaring done** — the agent cannot watch mp4 directly. Extract frames with ffmpeg and inspect each with vision_analyze.
- **Ken Burns slow on ARM for 1h+ videos** — `zoompan` filter renders every frame individually. On ARM (Termux), a 1h video with zoompan takes hours. Fix: drop zoompan for long videos, just scale+pad static images. `make_sleep.py` uses this simpler fast path.
- **1h+ video encoding time** — ffmpeg on ARM does ~2-3 MB/min for 1080p. A 200MB output takes ~90 min. Use `-preset fast -crf 28` (not `medium`) to cut time in half. For full production, offload encoding to a VPS/desktop.
- **`/tmp` is unwritable on Termux (Android)** — always use `~/_tmp` instead of `/tmp` for temp files. Create it with `mkdir -p ~/_tmp`. Writing to `/tmp` returns PermissionError.
- **Pexels video API: use curl, NOT Python urllib** — Python 3.13 `urllib.request.urlopen()` gets 403 Forbidden even with correct API key. Use `curl -sL -o file.mp4 "$LINK"` via subprocess or terminal. For photo downloads (Pexels images), urllib works if you set `User-Agent: Mozilla/5.0` header.
- **amix `duration` semantics differ by context:** For documentary videos (TTS is the primary output, ends with narration), use `duration=first` so the mix cuts when the TTS finishes. For sleep/ambient slideshows (music should play the full video length even after TTS ends), use `duration=longest`:\n  ```bash\n  # Documentary — end with narration:\n  [voice][bg]amix=inputs=2:duration=first[a]\n  \n  # Sleep — music continues after voice:\n  [voice][bg]amix=inputs=2:duration=longest[a]\n  ```\n- **`-shortest` with `-c:v copy` can truncate at keyframe boundaries** — use explicit `-t <seconds>` instead when you need exact length.\n- **Check free space before copying to Downloads:** Run `df -h /storage/emulated/0/` before `cp` to verify enough space. A 498MB uncompressed video needs ~700MB free (file + temp). If <1GB free, compress first (`-c:v libx264 -crf 28`) or clean temp files.\n- **Drawtext `%` escaping:** In ffmpeg drawtext, `%` is a format specifier. Use `\\%` (Python string `'\\%'`) for a literal `%`. Double-escaped `'\\\\%'` produces `\\%` which leaves a stray `%` error. Safest workaround: write out \"percent\" instead of `%` in overlays.
- **Video gen model selection is cached at session start** — changing `video_gen.model` in config.yaml mid-session has no effect until the Hermes session restarts. The gateway uses whatever model was active when the session began. If PixVerse comes back instead of LTX, accept it or restart the session.

- **PixVerse/FAL generated clips have NO audio stream** — the output from `video_generate` tool (via FAL gateway) is video-only. This causes `-shortest` to behave unpredictably when muxing with a TTS audio input (zero-byte output, "Conversion failed!" with AAC Qavg errors). **Fix:** use explicit `-t <seconds>` instead of `-shortest`, or add a silent audio track: `-f lavfi -i anullsrc=r=44100:cl=stereo` as a third input. Short-format: just use `-t` with the exact TTS duration.

- **Shorts TTS text must be ~300+ chars for 30-60s output** — a 5-line script (~70 chars) produces only 8-12s of audio. For a 60-second YouTube Short, write 8-12 lines of spoken content (~60 words, 300+ chars). Script template: word intro (5s) → pronunciation (5s) → meaning in target language (5s) → example sentence (10s) → detailed explanation (15s) → pronunciation tip (10s) → practice sentence (10s). Total: ~60s.

## YouTube Publishing

After a video is assembled and verified, publish it with Japanese-optimized metadata.

### Via mobile (manual — simple)

Copy the final `.mp4` to the phone's Downloads folder so the YouTube Studio app can pick it up:

```bash
cp ~/japan-channel/video-05-sakura.mp4 /storage/emulated/0/Download/
```

Then open **YouTube Studio** app → tap + → select video from Downloads.

### Thumbnails

Extract a frame from the video and overlay Japanese text with ffmpeg's `drawtext` filter:

```bash
# 1. Extract a frame at second 2-3
ffmpeg -y -ss 2 -i video.mp4 -vframes 1 -q:v 3 tn-raw.jpg

# 2. Overlay title text (white on semi-transparent black bar)
ffmpeg -y -i tn-raw.jpg \
  -vf "drawtext=text='桜':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.5:boxborderw=10" \
  tn-sakura.jpg
```

Font sizes: 48px for short titles (1-3 chars), 36px for longer titles. No external font files needed — ffmpeg's built-in font works for Japanese.

### Titles, descriptions & tags (Japanese SEO)

Japanese YouTube viewers respond to titles that start with the emoji flag 🇯🇵 followed by a kanji topic phrase. Template:

```
🇯🇵 {Topic in Kanji} - {Poetic Subtitle} | 隠された日本 | {Niche suffix}
```

Example: `🇯🇵 桜 - 春の訪れ | 隠された日本 | 睡眠用映像`

**Description template:**
```
{Poetic intro paragraph in Japanese}

【目次】
0:00 {Section 1}
...

#ハッシュタグ

{English tags for international reach}
```

**Tag template (12-15 tags, mix Japanese + English):**
```
{kanji topic}, 日本, 旅行, ドキュメンタリー, 睡眠用, {kanji topic} 2, ...
english topic, japan travel, hidden japan, ...
```

Store titles/descriptions/tags per video in a single `youtube_info.txt` file, organized by video number. Copy it to Downloads alongside thumbnails.

### Via YouTube Studio app (manual — preferred on Android)

1. Copy the final `.mp4` to the phone's Downloads folder:
   ```bash
   cp ~/japan-channel/video-05-sakura.mp4 /storage/emulated/0/Download/
   ```
2. Open **YouTube Studio** app on phone → tap **+** → **Upload video**.
3. Select video from Downloads.
4. Select thumbnail image (extracted frame, see below).
5. Paste title, description, tags from the `youtube_info.txt` file (see below).

### Thumbnails from video frames (free, $0)

**Free thumbnails** — extract a frame and overlay Japanese text. No image gen needed:

```bash
# 1. Extract a frame at second 2-3
ffmpeg -y -ss 2 -i video-05-sakura.mp4 -vframes 1 -q:v 3 tn-raw.jpg

# 2. Overlay Japanese title text (built-in ffmpeg font supports kanji)
ffmpeg -y -i tn-raw.jpg \
  -vf "drawtext=text='桜':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.5:boxborderw=10" \
  tn-05-sakura.jpg
```

Copy thumbnails + video + info to Downloads after each batch:
```bash
cp ~/japan-channel/thumbnails/tn-*.jpg /storage/emulated/0/Download/
cp ~/japan-channel/youtube_info.txt /storage/emulated/0/Download/
```

### YouTube SEO info file

Store all titles, descriptions, and tags in one `youtube_info.txt` per channel. Format:

```
## === VIDEO 5: 桜 - Sakura ===
File: video-05-sakura-free-sm.mp4

Title:
🇯🇵 桜 - 春の訪れ | 日本の美しい花 | 睡眠用映像

Description:
{Poetic intro in Japanese}
【目次】
0:00 {Section 1}
...
#ハッシュタグ

Tags:
桜, 花見, 春, 日本, 京都, サクラ, 花吹雪, 日本の風景, 
sakura, cherry blossom, japan spring, 睡眠用, リラックス, hidden japan
```

Japanese title template: `🇯🇵 {Kanji Topic} - {Poetic Subtitle} | 隠された日本 | {Niche suffix}`

### Via YouTube API (automated)

See **Step 7 (optional) — Auto-upload to YouTube** above.

### Telegram delivery

When delivering video to the user via Telegram (MEDIA: path):

- **File size limit:** Telegram bot API caps at **50MB**. Videos larger than 50MB will silently fail to send.
- **Workaround:** Re-encode with higher CRF or lower bitrate to stay under 50MB:
  ```bash
  ffmpeg -y -i large.mp4 -c:v libx264 -crf 30 -preset fast -c:a aac -b:a 64k small.mp4
  ```
- For 1h sleep slideshow videos, the default crf 28 ultrafast produces ~30-32MB which fits.

## Cost estimation rule (updated)

**Never estimate remaining Nous Portal balance in chat.** The user tracks it closely and has **personally corrected estimates twice** (once in this session: ~$9.98 → actual $8.96). Even a small miscalculation ($1.02 off) will be called out.

**Never say '~' or 'approximately' with real numbers** — the user expects accuracy. If you don't know, say: "Anh vào **portal.nousresearch.com** → Usage để xem chính xác nhé." Or ask the user directly.

When budgeting for a new video, calculate costs from scratch and present them as a table. Default to free. Only escalate to paid if free is genuinely unavailable and the user has explicitly approved.

## Verification

After assembly, verify each output:
```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 video-02-aokigahara.mp4
# Should be ~95 (matches TTS), NOT 35000
```
Check the audio track is present and the video ends roughly when narration ends.

## Project layout (reference)

```
japan-channel/
├── tts-video-0N-jp.txt      # JP narration scripts
├── audio/tts-video-0N-jp.ogg # edge-tts output
├── stock-v2/
│   ├── pexels_download.py
│   ├── assemble.py
│   ├── v2_aokigahara/        # downloaded clips
│   ├── v3_food/
│   └── v4_zen/
├── video-01-yakushima-jp.mp4
├── video-02-aokigahara.mp4
├── video-03-food.mp4
└── video-04-zen.mp4
```

## Channel variants

The same core pipeline (edge-tts + Pexels stock + ffmpeg) works across multiple niches. Key differences per channel:

| Channel | Language | TTS voice | Niche CPM | Content type |
|---------|----------|-----------|:---------:|-------------|
| 🇯🇵 Hidden Japan | Japanese | ja-JP-NanamiNeural | $16-20 (sleep) | Documentary, sleep |
| 🇦🇺 Australia Finance | English | en-AU-NatashaNeural | $15-25 (finance) | Superannuation, education |
| 🇬🇧 English Learning Shorts | English | en-US-JennyNeural | $18-22 (education) | 60s shorts, vocabulary |

### Australia Finance channel setup

**Target:** Vietnamese-Australian audience explaining Australian superannuation in English (or bilingual).

**TTS:** Use `en-AU-NatashaNeural` (Australian female voice) — free via edge-tts, good quality for finance content.

**Stock clips (Pexels)** — queries that return relevant Australian finance footage:
```bash
# Good Pexels video queries for AU finance:
australian+dollars+counting
australian+stock+exchange
sydney+opera+house+harbour
retirement+planning
older+couple+retirement
australian+bank+building
coins+investment+graph
australian+passport+money
```

**Script source:** Write content about Australian superannuation topics (SG rate, salary sacrifice, fund types, fees, SMSF, co-contribution). Content is evergreen — super rules change slowly.

**Assembly approach:** For finance videos, re-encoding the full 7+ min video on Termux takes 7+ min at ~0.27x speed with `preset=fast`. To avoid this:
1. Concat stock clips with `-c copy` (instant)
2. Mix audio with `-c:v copy` (instant, no video re-encode)
3. Only re-encode if file is too large (>500MB) or if text overlays are needed

**Pexels URL note for finance clips:** Some Pexels video download links (especially for 4K/8K clips) return 403 when accessed via Python `urllib.request.urlretrieve()`. Always use `curl -sL -o file.mp4 "$LINK"` via subprocess or terminal tool.

**Cost:** $0 for TTS + stock + assembly. Only ~$0.07 for LLM tokens across 10 scripts if using DeepSeek API.

#### English Learning Shorts niche

**Market data (2026):** $11.88 RPM, 21x growth, only 10K competing channels. Fully faceless.

**Format:** 60s vertical shorts (1080×1920) — one English word/idiom per short.

**Reference file:** `references/english-shorts-production.md` contains the batch production script template, drawtext-specific pitfalls (slashes in phonetic text, special characters), and kburns-slideshow installation/usage notes for Termux.

**Text appearance timing (for ffmpeg drawtext):**
To avoid overcrowding the frame, show text elements sequentially as the narrator speaks them:

| Time | Element | Description |
|:----:|:--------|:------------|
| 0-2s | **Word** only | Large (72px), centered high |
| 2-4s | + Phonetic | Yellow (32px), below word |
| 3-5s | + Vietnamese meaning | White (46px), center |
| 4+ s | + Example sentence | Small (24px), bottom of frame |

Implement via `enable='between(t,START,END)'` on each drawtext. This keeps the learner focused on one thing at a time.

**Vietnamese text in drawtext requires fontfile:**
On Termux, ffmpeg's default font does not render Vietnamese characters (ê, ơ, ư, ể, ủ, ấ...). Always specify:
```
:fontfile=/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf
```
Without it, drawtext either fails (exit code 234) or renders blank boxes.

**Production options (ranked by quality):**

| Approach | Quality | Speed | Best for |
|----------|:-------:|:-----:|----------|
| CapCut mobile app | ⭐⭐⭐⭐⭐ | Fast | Final polish, effects |
| ffmpeg drawtext | ⭐⭐ | Fast | Quick drafts, testing |
| VLLO / InShot | ⭐⭐⭐⭐ | Medium | Mobile-first |

**ffmpeg-only approach limitations:** The user explicitly questioned "Làm bằng ffmpeg à?" — ffmpeg-produced shorts are basic (solid color background, static text-only). They lack animations, transitions, and professional polish. **For production-grade shorts, recommend the user edit in CapCut or InShot** — ffmpeg can generate the voiceover and stock clips as raw assets, then the user assembles in a mobile app.

**Raw asset generation with ffmpeg for CapCut import:**
```bash
# Generate assets for each short:
# 1. TTS voiceover (import as audio track)
edge-tts ... en-US-JennyNeural ... tts_01.ogg

# 2. Stock background video (import as video track)
curl -sL pexels_video_url -o bg_01.mp4

# User then layers: bg video → voiceover → animated text overlays → effects in CapCut
```

**Text overlay tip for ffmpeg drafts:** Avoid special characters (`%`, `$`) in drawtext text= — they cause "Stray %" errors. Write "percent" instead of "%". Vietnamese Unicode characters require explicit `fontfile=` pointing to a TTF that supports them (e.g. DejaVuSans.ttf on Termux).

## Video format options

### Option A — Stock video clips (default)
Uses `scripts/assemble.py`: download Pexels stock clips + concat + slow-mo + mux TTS. Best for documentary B-roll.

### Option B — Slideshow (static images + voice + ambient) ⭐  
Best for sleep/study/relaxation niches. **"Sleep đâu cần đẹp"** — static images are fine and the user confirmed this — no AI video gen needed.

Uses `scripts/slideshow.py` or `scripts/make_sleep.py`: load static images (from Pexels photo API) → apply Ken Burns zoom → mux voice + ambient music. Proven by 1M+ view channels like **Sleepless Historian**, **Boring History Bites**, **Dreamoria**.

Suitable for: sleep/study documentaries, historical narratives, poetry/meditation content.

#### Short form (2-30 min):
```bash
# scenes.txt: path/to/image.jpg|"Subtitle"|seconds
python3 scripts/slideshow.py scenes.txt audio/tts-video.ogg output.mp4
```

#### Free background music for sleep videos

Pink noise/sine drone is NOT acceptable for sleep videos — the user rejected it ("sleep phải có nhạc nền"). Use real relaxing Japanese music instead.

**Free sources:**
- **Tunetank.com** (tunetank.com/discover/genres/japanese/) — royalty-free Japanese tracks, downloadable via curl. Preview URLs pattern: `https://d1s1y0ui543e5o.cloudfront.net/tracks/{TRACK_ID}/preview/{HASH}.mp3`. Loop with `-stream_loop N` to fill 1h.
- **Pixabay Music** (pixabay.com/music/search/japanese/) — 993+ tracks, needs JS for browsing. Use browser tool to find a track, then curl the .mp3 link.

**Loop a track to 1h:**
```bash
ffmpeg -y -stream_loop 35 -i track.mp3 -c copy -t 3600 bg_music_1h.mp3
```

**Mix into video** (volume 0.15 so it doesn't overpower narration):
```bash
-filter_complex "[1:a]volume=1.0[voice];[2:a]volume=0.15[bg];[voice][bg]amix=inputs=2:duration=longest[a]"
```

**1h file sizes:** music-only ~55MB at 128kbps. Mix with slideshow ~30MB video → total ~85MB.

#### Telegram delivery

When delivering video to the user via Telegram (MEDIA: path):

- **File size limit:** Telegram bot API caps at **50MB**. Videos larger than 50MB fail silently.
- **Workaround:** Re-encode with higher CRF or lower bitrate to stay under 50MB:
  ```bash
  ffmpeg -y -i large.mp4 -c:v libx264 -crf 30 -preset fast -c:a aac -b:a 64k small.mp4
  ```
- For 1h sleep slideshow at crf 28 ultrafast → ~30-32MB (fits easily).
- For 1h sleep with music (85MB total) → exceeds limit. Either compress harder or split.

#### Long form (30-60 min, sleep video):
1. Collect 8-12 beautiful landscape images into `images/` dir (use Pexels photo API — see Step 3b)
2. Write a slow Japanese narration as `sleep_script.txt`
3. Run: `python3 scripts/make_sleep.py`
4. Output: 1h video with TTS + ambient background (pink noise + sine wave)

#### Pexels photo API (for slideshow still images)
Use the same API key as video. Photos are free with same license terms.
```bash
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/v1/search?query=japan+landscape+forest&per_page=8" \
  | python3 -c "import sys,json,os,urllib.request
for i,p in enumerate(json.load(sys.stdin)['photos']):
    url = p['src']['large']
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})) as r, open(f'images/img_{i:02d}.jpg','wb') as f: f.write(r.read())
    print(f'img_{i:02d}.jpg ({p[\"width\"]}x{p[\"height\"]})')
"
```
Photos tend to be portrait/landscape mixed — slideshow script auto-scales to 1080p with padding.

```bash
# scene.txt format:
path/to/image.jpg|"Japanese subtitle text"|duration_seconds

python3 scripts/slideshow.py scene.txt audio/tts-video.ogg output.mp4
```

See `references/slideshow-channels.md` for channel analysis and format breakdown.

### Visual effects (ffmpeg drawtext, Termux-safe)

These effects are CPU-cheap and work on ARM/Termux at `-preset ultrafast` speeds.

#### Japanese title overlay (persistent brand bar)

Add a Japanese title bar at the bottom of every video — especially important for sleep/relaxation content. The semi-transparent black bar doesn't distract:

```bash
-filter_complex "\
    ...\  # video processing
    drawtext=text='静寂の日本':fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-150:\
      box=1:boxcolor=black@0.4:boxborderw=12:alpha=0.7:enable='between(t,0,3600)',\
    drawtext=text='── 眠りの旅 ──':fontsize=32:fontcolor=white@0.6:x=(w-text_w)/2:y=h-85:\
      enable='between(t,0,3600)'[v];\
    [1:a]...\"
```

Parameters: `fontsize` 48-52 for main title, 28-32 for subtitle. Both stay on-screen for the full duration.

#### Snow effect (❄ falling animation)

For winter/calming videos, add falling snow using `drawtext` with the ❄ emoji. Distribute 7-9 flakes across the frame with varying sizes (20-48px), speeds (30-55 px/s), and opacities (0.3-0.6 alpha) for a natural look:

```bash
drawtext=text='❄':fontsize=36:fontcolor=white@0.5:x=100:y=mod(0-t*50\,1100):enable='between(t,0,3600)',\
drawtext=text='❄':fontsize=24:fontcolor=white@0.3:x=350:y=mod(200-t*40\,1100):enable='between(t,0,3600)'
```

Key formula: `y=mod(offset-t*speed\,1100)` — starts at `offset` pixels from top, falls at `speed` px/s, wraps at 1100px (just past frame bottom). The `enable` clause keeps it active for the whole 1h.

**Do NOT use `geq` or particle filters** for snow on ARM — they're 100× slower. `drawtext` with emoji is fast enough for near-realtime encoding on Termux.

### Thumbnail consolidation note

The skill now has two sections under YouTube Publishing that cover the same thumbnail technique (one under "### Thumbnails" and another under "### Thumbnails from video frames (free, $0)"). Both are preserved for compatibility — use the section under **Via YouTube Studio app** which has the more complete instructions.

## Bonus: Generate Word reports

Use `scripts/makedocx` to create formatted .docx from markdown — no dependencies, pure Python stdlib (zipfile + xml). Supports: `#` headings, `**bold**`, pipe `|table|`, auto-timestamp.

```bash
cat monthly-report.md | python3 scripts/makedocx report.docx "Hidden Japan — Tháng 7/2026"
```

Ideal for: YouTube financial reports (revenue, views, costs), production logs, handoff docs.

Copy `scripts/makedocx` anywhere — standalone, no `pip install` needed.

## Review technique (agent-side verification)

The agent CANNOT play mp4 directly. To verify a rendered video:

```bash
# Extract 4 frames (start, 1/3, 2/3, end)
ffmpeg -y -i video.mp4 -frames:v 1 -ss 00:00:05 _frames/f1.jpg
ffmpeg -y -i video.mp4 -frames:v 1 -ss 00:00:30 _frames/f2.jpg
ffmpeg -y -i video.mp4 -frames:v 1 -ss 00:01:00 _frames/f3.jpg
ffmpeg -y -i video.mp4 -frames:v 1 -ss %TIMESTAMP% _frames/f4.jpg
# Then inspect each with vision_analyze (the tool the agent uses)
```

Check for:
- Scene matches the script topic (not generic/off-topic footage)
- No people's faces violating consent (Pexels clips can include identifiable people)
- Subtitles visible and correctly formatted
- Audio duration vs video duration consistency

## Model comparison for context

| Model | Strength | Cost | Best for |
|-------|----------|------|----------|
| hy3 (Tencent Hunyuan) | Free via Nous Portal | $0 | Daily scripting, content |
| DeepSeek V4 Flash (284B MoE) | 1M context, near-frontier | ~$0.14/M | Long scripts, reasoning |
| Claude Sonnet 4 | Best writing + coding | ~$3/M in | High-quality scripts |
| GPT-4 | Baseline, stable | ~$10/M in | Legacy compatibility |

## References
- `references/pexels-queries.md` — Pexels search queries verified per episode. Avoids topic-drift (e.g. `'mount fuji forest'` returns lake/Kawaguchi shots, not Aokigahara "Sea of Trees").  
- `references/channel-analysis.md` — Competitor channel benchmarks (Scenic Relaxation 4.8M views, Relaxation Film 3.2h format, Abroad in Japan). Duration targets, title templates, and niche-specific user preferences.
- `references/slideshow-channels.md` — Sleepless Historian / Boring History Bites / Dreamoria format analysis: static AI images + voiceover + long-form (2-10h) sleep documentary.
- `references/review-video.md` — Frame-extraction review technique for agents that can't play video files.
- `references/youtube-seo-jp.md` — Japanese title/description/tag templates for YouTube publishing.
- `references/drawtext-pitfalls.md` — ffmpeg drawtext pitfalls on Termux: percent escaping, Vietnamese unicode fonts, hex color syntax, enable-expression performance on ARM, and common exit-code-234 causes.
- `references/llm-routers.md` — Free LLM router options: built-in router, 9Router (Windows), OpenRouter.
- `references/colab-video-gen.md` — LTX-Video generation on Google Colab free T4 GPU.
- `references/storage-management.md` — Storage sizing, cleanup strategies, and Telegram 50MB limit workarounds.
- `references/english-shorts-production.md` — English learning shorts batch production, drawtext pitfalls, kburns-slideshow install.
