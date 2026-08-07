---
name: youtube-niche-australia-finance
version: 3.0.0
author: Quan Vu
description: "YouTube Australia Finance channel — 2026 policy compliance, verified RPM data, free Edge-TTS pipeline, YouTube mass-produced content avoidance guide."

# YouTube Niche Australia — Finance Documentary Channel

## Overview

Build a faceless YouTube channel targeting Australian personal finance niches. **DEFAULT: 100% free pipeline** (Pexels stock + edge-tts + ffmpeg), same architecture as the Japan series. Optionally upgrade to AI video gen (PixVerse/LTX) only when:
1. User has Nous Portal credit
2. User explicitly approves the cost
3. Cost is estimated and shown in a table first

**Cost rule (MANDATORY):** Before producing ANY video, present a cost estimation table. Default to $0 (free pipeline). Only escalate to paid if free genuinely can't work AND user approves. The user has personally corrected balance estimates twice — never guess or approximate.

**⚠️ Cost estimation BEFORE production — the user explicitly demands this.** "Trước khi làm video phải dự toán chi phí." Do NOT skip this step. Show a full table with every component costed. If the total is $0, state "$0" clearly. The user has rejected videos that were produced without prior cost estimate, even when the final cost was $0.

**REAL-WORLD DISCOVERY (Jul 2026):** Seedance 2.0 is NOT available through Nous Portal gateway — returns HTTP 402. PixVerse V6 ($0.0053/clip) and LTX 2.3 ($0.0017/clip) work reliably.

## ⚠️ YouTube Policy 2026 — Must Read Before Starting

### Jan 2026 Crackdown
YouTube removed **16 channels (35M subs, 4.7B views)** under "inauthentic content" policy.
- NOT because of AI usage
- Because content was **mass-produced** — same template, little variation between videos

### Definition of mass-produced (what to avoid)
Content that looks like it came from a single template with minimal variation, or easily reproducible at scale.

### 3-Strike Penalty System
1. ⚠️ Warning
2. ⛔ **90-day suspension** from YPP (no monetization)
3. ❌ **Permanent removal** from YouTube Partner Program

### ✅ 3 Things You MUST Do
1. **Bật disclosure** — YouTube Studio → "Altered or synthetic content" (free, 2 min, no RPM impact)
2. **Đa dạng hóa format** — không để mọi video cùng khuôn intro/giọng/stock clip
3. **Nội dung có research** — không chỉ đọc wiki, có phân tích + góc nhìn riêng

---

## Niche Research (Australia)

### RPM Data 2026 (Verified)
| Niche | RPM | Competition | Notes |
|-------|:---:|:-----------:|-------|
| **Personal Finance / Investing** | $14-38 | 🟡 Moderate | Highest RPM |
| **AI Tools & Tutorials** | $8-15 | 🟢 Low | Fastest growing |
| **Make Money Online** | $10-25 | 🟡 Moderate | AI format |
| **Luxury / Wealth** | $12-18 | 🟢 Low | Good for faceless |
| **Health & Wellness** | $10-18 | 🟡 Moderate | |
| **True Crime Documentary** | $8-12 | 🔴 High | |
| **Nature / Wildlife** | $5-8 | 🟢 Low | Easiest production |
| ❌ Music Relax / ASMR | $0.50-2.50 | 🔴 Extreme | Avoid |

### Top 3 Niches (Australia-specific)
1. **Superannuation & Retirement** — CPM $28-48, near-zero competition in documentary format
2. **Cost of Living / Economy** — CPM $24-40, very low competition
3. **Property Market / Housing Crisis** — CPM $30-46, low competition

### Why Finance Australia Works in 2026
- **75% traffic from Search** (not Suggested) — SEO titles matter more than retention
- **RPM $14-38** — highest across all niches
- **Low competition** for Superannuation-specific content
- AI/faceless format works: stock footage + voiceover + data visualization

## Free Pipeline (Pexels + edge-tts + ffmpeg) — DEFAULT

Use this as the primary production path. Costs $0 per video.

### 1. Extract VO text from script
```bash
python3 -c "
import re
with open('script-video-01-superannuation.md') as f:
    parts = []
    for match in re.finditer(r'\*\*VO:\*\*(.+?)(?=\*\*\[|\*\*VISUAL|\n#)', f.read(), re.DOTALL):
        vo = re.sub(r'\*\*', '', match.group(1).strip())
        parts.append(vo)
open('tts-video-01.txt','w').write(' '.join(parts))
print(f'Extracted {sum(len(p) for p in parts)} chars')
"
```

### 2. Generate TTS (edge-tts, FREE)
Use **en-AU-NatashaNeural** (Australian female voice) for Australian finance content. It matches the audience accent perfectly.

```bash
pip install edge-tts
python3 -c "
import asyncio, edge_tts
text = open('tts-video-01.txt', encoding='utf-8').read()
async def gen():
    tts = edge_tts.Communicate(text, 'en-AU-NatashaNeural', rate='-5%')
    await tts.save('tts-full.ogg')
asyncio.run(gen())
"
```

For scripts longer than ~5000 chars, split at sentence boundaries:
```bash
head -c 2700 tts-video-01.txt > chunk1.txt
tail -c 2600 tts-video-01.txt > chunk2.txt
# Generate both in parallel, then concat:
ffmpeg -y -i tts-01-p1.ogg -i tts-01-p2.ogg \
  -filter_complex "concat=n=2:v=0:a=1" tts-full.ogg
```

Voice choices for edge-tts:
| Voice | Use case |
|-------|----------|
| `en-AU-NatashaNeural` | **Australian finance** — best match, documentary tone |
| `en-AU-WilliamMultilingualNeural` | Male AU voice |
| `en-US-JennyNeural` | Warm US female — alternative if AU isn't available |
| `en-GB-SoniaNeural` | British female — for UK/global content |

### 3. Download free stock clips (Pexels)
```bash
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/videos/search?query=australian+dollars+money&per_page=1&orientation=landscape" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['videos'][0]['video_files'][0]['link'])"
```

Download each clip with curl (NOT Python urllib — gets 403):
```bash
curl -sL -o stock/clip_1.mp4 "https://videos.pexels.com/video-files/..."
```

Collect 4-8 clips per video. Check resolutions:
```bash
ffprobe -v error -show_entries stream=width -of default=noprint_wrappers=1:nokey=1 clip_1.mp4
```

Pexels license: free for commercial use, no attribution, modification allowed.

### 4. Assemble (ffmpeg, NO re-encode)
Fastest path — concat clips with `-c copy`, then mix audio:
```bash
# Build concat list (loop clips to cover TTS duration)
> clips.txt
for i in 1 2 3 4; do echo "file 'stock/clip_${i}.mp4'" >> clips.txt; done
# Loop many times
for _ in $(seq 1 40); do cat clips.txt >> clips_loop.txt; done

# Concat clips (copy, no re-encode — instant)
ffmpeg -y -f concat -safe 0 -i clips_loop.txt -c copy concat_raw.mp4

# Mix TTS + background music, cut to length
ffmpeg -y -i concat_raw.mp4 -i tts-full.ogg -i bg_music.mp3 \
  -filter_complex "[1:a]volume=1.5[voice];[2:a]volume=0.08[bg];\
    [voice][bg]amix=inputs=2:duration=first[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -t 438 \
  video-au-super.mp4
```

**Pitfalls:**

- `-c:v copy` is instant but produces large files (uncompressed). For Telegram delivery (50MB cap), re-encode with `-c:v libx264 -crf 28 -preset ultrafast`.
- Do NOT use `-shortest` — it can truncate unexpectedly with copy mode. Use explicit `-t <seconds>` instead.
- **PixVerse/LTX clips from FAL gateway have NO audio stream.** They are video-only. Running `-shortest` with these clips + TTS produces zero-byte output with AAC "Conversion failed!" error. Fix: use explicit `-t <tts_duration>` instead of `-shortest`, or add a silent audio track: `-f lavfi -i anullsrc`.
- **Clip variety matters.** The user deleted the first AU finance video because looping only 4 clips for 7+ minutes looked amateur. Minimum 8 unique clips per video, or mix clips with static infographic slides.
- **Check free space before `cp` to Downloads:** Run `df -h /storage/emulated/0/` before copying. Large uncompressed videos (300-500MB) can fill the device. If <1GB free, compress first or clean temp files.
- `amix duration=first` uses the TTS length. Audio-only mixing is fast (~10x realtime).
- **Clip variety matters:** Looping only 4 clips for 7+ minutes looks amateur. User deleted the first version. Minimum 8 unique clips, or mix clips + static infographic slides.
- **Pexels clip quality varies wildly:** One clip may be 37MB (sharp 1080p), another 2.7MB (low bitrate). Check with `ffprobe` and reject clips below ~5 Mbps.
- **Drawtext `%` escaping:** In ffmpeg drawtext, `%` is a format specifier. Use `\%` (Python `''\\%''`) for literal `%`. Safest: spell out "percent" instead.
- **Check free space before `cp` to Downloads:** Use `df -h /storage/emulated/0/`. If <1GB free, compress first or clean temp files.

### 5. Download/upload to Downloads
```bash
cp video-au-super.mp4 /storage/emulated/0/Download/video-au-superannuation.mp4
```

## Cost Estimates

### ✅ Free pipeline (DEFAULT — use this first)
| Component | Solution | Cost |
|-----------|----------|:----:|
| Script | Agent writes | $0 |
| TTS | edge-tts Natasha (AU) | $0 |
| Stock clips | Pexels API (4-8 clips) | $0 |
| Background music | Tunetank free track | $0 |
| Assembly | ffmpeg | $0 |
| Thumbnail | Frame from video | $0 |
| **Total per video** | | **$0** |

### 💰 Paid upgrade (only if user approves)
| Component | Via Nous Portal (subsidized) | Via FAL Direct |
|-----------:|:--------------------------:|:--------------:|
| PixVerse clips (32×) | ~$0.17 | ~$14.40 |
| Thumbnail (Flux) | $0.006 | $0.006 |
| **Total per video** | **~$0.18** | **~$14.41** |
| $10 budget | ~55 videos | ~0.7 videos |

**Always show both tables before spending. Default to $0.**

## Infrastructure Setup

### Option A: Free pipeline (no tools needed)
No special Hermes tools required. Just edge-tts (pip install) + ffmpeg + Pexels API key.

### Option B: AI video gen (requires Nous Portal credit)

### 1. Enable video_gen toolset
```bash
hermes tools enable video_gen          # CLI: enables the toolset
hermes tools                            # INTERACTIVE TUI (required): arrow-key to 🎬 Video Generation
                                        # → Enter → pick "Nous Subscription" → pick model
```
**PITFALL:** `hermes tools enable video_gen` has NO `--backend` flag. The backend provider must be selected via the interactive TUI (`hermes tools`). Without this step, `video_generate` will fail with "No video generation backend is configured".

### 2. Set config values (after TUI backend selection)
```bash
hermes config set video_gen.use_gateway true
hermes config set video_gen.model fal-ai/pixverse/v6/text-to-video
```
LTX 2.3 alternative: `fal-ai/ltx-2.3-22b/text-to-video`

## Parallel Multi-Country Niche Research (General Pattern)

Research multiple YouTube markets simultaneously using `delegate_task`. Each subagent works independently and returns 5-7 niche suggestions with CPM estimates and competition analysis.

```python
delegate_task(tasks=[
    {"goal": "Research YouTube niches for [Country A]...", "context": "Language, audience, production constraints"},
    {"goal": "Research YouTube niches for [Country B]...", "context": "..."},
])
```

Results arrive asynchronously. Each saves a full report file + delivers a summary to the conversation.

## Project Directory Structure

Convention for organizing a channel's files — copy this structure for each new channel:

```
<channel-name>/
├── script-video-01-<topic>.md       # Script with [VISUAL:] + **VO:** format
├── script-video-02-<topic>.md       # Continue numbering sequentially
├── publishing-plan.md               # 10-video roadmap + SEO keywords + monetisation
├── production-workflow.md           # Step-by-step editing guide for the user
├── scene-list-video-01.md           # Generated clip URLs mapped to timeline
├── script-video-01-VO.txt           # Extracted voiceover text (grep -> file)
├── audio/
│   ├── tts_<timestamp>.ogg          # TTS chunk 1 (OpenAI via Nous Portal)
│   └── tts_<timestamp>.ogg          # TTS chunk 2
├── assets/
│   ├── thumbnail-video-01.png       # Flux 2 Klein generated thumbs
│   └── thumbnail-video-02.png
└── video-samples/
    └── test-clip.mp4                # Generated test/trial clips
```

## Delivery to Android Users

On Termux Android, package and share via Android share sheet:

```bash
cd /path/to/project && tar czf ../project-name.tar.gz .
pkg install termux-api -y            # one-time install
termux-share ../project-name.tar.gz  # opens Android "Share via" sheet
```

The user selects "Save to Drive" (Google Drive), Telegram, email, or any target from the Android share sheet. No OAuth needed.

### Bulk Download PixVerse Clips to Android Movies/

For large batches (20-32 clips per video), download directly to `/storage/emulated/0/Movies/` which CapCut can access. Use parallel curl (4 concurrent) in a background terminal process:

```python
terminal(
    command="""cd /storage/emulated/0/Movies/.../videoN/
curl -sL "url1" -o scene-01.mp4 &
curl -sL "url2" -o scene-02.mp4 &
# ... batch of 4 ...
wait
# ... next batch ...
echo "Done" """,
    background=True, notify_on_complete=True, timeout=300
)
```

See `references/android-delivery.md` for full details, known restrictions (Android 13+ Scoped Storage blocks audio writes to Movies/), and workarounds.

## Production Workflow

**⚡ Multi-video batch strategy:** When producing 3+ videos in one session, batch by phase not by video — TTS for all videos first (quick API calls), then clips for all videos (the bottleneck, 4-per-turn parallel), then thumbnails, then scene lists. This minimizes overhead and keeps the pipeline flowing.

### Cron Job Mode Constraints

When running this workflow as a **scheduled cron job** (no user present), the following are BLOCKED:
- **`execute_code`** — denied ("Cron jobs run without a user present to approve it")
- **Foreground terminal with `&`** — denied ("Foreground command uses '&' backgrounding")
- **`background=True` without `notify_on_complete=True`** — runs silently, never surfaces

**Working pattern for cron-mode clip download:**
Use sequential foreground `terminal()` calls, one per clip URL. Each call takes ~5-15s per clip with a `timeout=30`. You CAN batch up to 4 independent `terminal()` calls in the same assistant turn (the runtime executes them concurrently) — this is the closest cron mode gets to parallel. For 18 clips, use 5 turns of 4 concurrent calls.

```bash
# CORRECT for cron mode — run 4 per turn for concurrency:
terminal(command="curl -sL 'url1' -o /path/scene-01.mp4", timeout=30)
terminal(command="curl -sL 'url2' -o /path/scene-02.mp4", timeout=30)
terminal(command="curl -sL 'url3' -o /path/scene-03.mp4", timeout=30)
terminal(command="curl -sL 'url4' -o /path/scene-04.mp4", timeout=30)
# next turn: scenes 5-8, etc.
```

### 1. Script Writing
Write 10-min documentary script with 6-7 sections. Each scene has visual + VO. Format:
```
### 00:00 – Section Title (duration)
**[VISUAL: Description of the visual scene to generate]**
**VO:** Voiceover text spoken by TTS
```

## TTS Voiceover

Two options, use Edge TTS when OpenAI credits are limited:

### Option A: OpenAI TTS (via Nous Portal, uses credits)

- Extract **VO:** lines from script:
  ```bash
  grep '^\*\*VO:\*\*' script.md | sed 's/^\*\*VO:\*\* *//' > script-VO.txt
  ```
- Split into chunks under 3800 chars for OpenAI TTS (hard limit 4096). Find sentence boundaries:
  ```python
  text = open('script-VO.txt').read()
  split_at = text.rfind('. ', 3500, 3900)  # find last sentence break
  chunk1 = text[:split_at+1]; chunk2 = text[split_at+1:]
  ```
- Generate via `text_to_speech` tool through Nous Portal (OpenAI TTS provider)
- TTS files land in ~/.hermes/cache/audio/ — copy to project dir after

### Option B: Edge TTS (FREE, no API key required)

```bash
pip install edge-tts
hermes config set tts.provider edge
hermes config set tts.use_gateway false   # REQUIRED — edge is local, must disable gateway
```

**PITFALL — use_gateway:** Edge TTS silently fails with "No audio was received" if `tts.use_gateway` is `true`. Always set both provider AND use_gateway.

**English voices:** `en-US-JennyNeural` (female, warm), `en-US-GuyNeural` (male), `en-GB-SoniaNeural` (British).

Usage (documentary-style narration, rate=-5% or -10% for pacing):
```python
import asyncio, edge_tts
text = open('script-VO.txt', encoding='utf-8').read()
tts = edge_tts.Communicate(text, 'en-US-JennyNeural', rate='-10%')
asyncio.run(tts.save('audio/voiceover.ogg'))
```

Edge TTS has no character limit (unlike OpenAI's 4096 cap). Full script fits in one call.

### Concatenating TTS Files (either provider)

Do NOT use ffmpeg's `concat:` protocol (`ffmpeg -i "concat:file1|file2"`) — it fails because `~` is not expanded in ffmpeg protocol strings. Use `filter_complex` instead:
```bash
ffmpeg -y -i "/full/path/chunk1.mp3" -i "/full/path/chunk2.mp3" \
  -filter_complex "concat=n=2:v=0:a=1" tts-full.mp3
```

### 3. Video Clip Generation (Bulk Parallel)
Extract **all [VISUAL:** prompts from the script. Batch-generate by calling `video_generate` in parallel (4 per turn is safe). PixVerse V6 generates ~1s clips in ~20-30s.

A starter script template is at `templates/script-structure-template.md` (10-min long-form) — copy it for each new video. A compact 6-scene short-form template is at `templates/script-short-format-template.md` for ~1-2 min documentary-style videos.

**Scene list template** — write a markdown file mapping each scene to its video URL:
```markdown
| Scene | Time | Description | URL |
|:-----:|:----:|-------------|-----|
| 1 | 00:00 | Coins flying into super account | url... |
```

**PITFALL:** `video_generate` from `execute_code` is NOT available (only terminal, read_file, write_file, etc.). Must call `video_generate` directly as a top-level tool.

### 4. Write Scene List

After all clips are generated, write a `scene-list-video-NN.md` mapping each scene to its generated URL. This is an essential handoff step — the scene list is what the user (or the bulk download script) uses to know which URL goes where. See `references/scene-list-template.md` for format + editing instructions.

### 5. Thumbnail
Use `image_generate` tool with Flux 2 Klein ($0.006/thumb):
- Landscape aspect ratio
- Finance style: gold/blue, bold text area, Australian landmarks
- Clickbaity YouTube style — big numbers, dramatic lighting

### 6. Cron Job Reminders
Schedule twice-weekly publishing reminders via Telegram:
```bash
cronjob(action="create", name="YouTube AU - Nhắc Thứ 3", schedule="0 7 * * 2", prompt="...")
cronjob(action="create", name="YouTube AU - Nhắc Thứ 5", schedule="0 7 * * 4", prompt="...")
```
Repeat `forever` by default. Use cron expressions (5-field), not duration strings.

## Video Models Comparison (Nous Portal Pricing Jul 2026)

| Model | Portal Price | Quality/100 | Duration | Notes |
|-------|:-----------:|:-----------:|:--------:|-------|
| **PixVerse V6** | **$0.0053/clip** | 65 | ~10s | ✅ Best value. Recommended default. |
| **LTX 2.3 22B** | **$0.0017/clip** | 55 | ~20s | ✅ Cheapest, works reliably. |
| **Seedance 2.0** | $0.0147/clip | 85 | ~15s | ❌ HTTP 402 on Portal gateway. Needs direct FAL_KEY. |
| **Veo 3.1** | $0.42/clip | 90+ | ~10s | ⚠️ Premium, expensive. |
| **Kling V3 4K** | $0.441/clip | 90+ | ~10s | ⚠️ Premium, expensive. |

**⚠️ PRICING REALITY CHECK:** The prices above are **Nous Portal subsidized rates**, approximately **85× cheaper than FAL direct pricing**. If you switch to `use_gateway: false` and provide a FAL_KEY directly, actual FAL prices are:

| Model (FAL Direct) | Price/s | 10s clip cost |
|-------------------|:-------:|:-------------:|
| PixVerse V6 (720p) | $0.045 | **$0.45** |
| LTX 2.3 (1080p) | $0.06 | **$0.60** |

A $10 FAL top-up buys ~22 PixVerse clips (10s), not 1887. FAL error on exhaustion: "User is locked. Reason: Exhausted balance."

Upload script location: `~/.local/bin/yt_upload.py`.

## Rough-Draft Preview via ffmpeg (Android Termux)

Before the user edits in CapCut, create a rough assembly to demonstrate the flow:

```bash
# 1. Copy clips + TTS to working dir
mkdir -p ~/video-edit && cd ~/video-edit
cp /path/to/clips/scene-*.mp4 .
cp /path/to/tts-part1.mp3 tts-full.mp3  # or concat part1+part2

# 2. Create concat list of all clips (loop the list x10 if clips are short)
for f in scene-*.mp4; do echo "file '$f'" >> clips.txt; done
for i in $(seq 1 10); do cat clips.txt >> clips-loop.txt; done

# 3. Concat clips + overlay TTS audio (use explicit -t, NOT -shortest)
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 tts-full.mp3
# Use the TTS duration as -t value
ffmpeg -y -f concat -safe 0 -i clips-loop.txt \\\n  -i tts-full.mp3 \\\n  -c:v libx264 -preset ultrafast -crf 28 \\\n  -c:a aac -b:a 128k -t 438 -pix_fmt yuv420p \\\n  draft-video.mp4
  -i tts-full.mp3 \
  -c:v libx264 -preset ultrafast -crf 28 \
  -c:a aac -b:a 128k -shortest -pix_fmt yuv420p \
  draft-video.mp4

# 4. For Telegram delivery (under 50MB), compress further
ffmpeg -y -i draft-video.mp4 \
  -c:v libx264 -preset ultrafast -crf 35 -b:v 500k \
  -c:a aac -b:a 48k -s 480x270 \
  preview.mp4
```

The draft is NOT for publication — it helps the user understand timing before committing to a full CapCut edit.

## Opening Android Folders for the User

When the user can't find files in CapCut, open the target folder via Android's content provider:

```bash
am start -a android.intent.action.VIEW \
  -d "content://com.android.externalstorage.documents/document/primary%3AMovies%2Faustralia-channel-clips"
```

This opens the Android Files app at the exact folder, so the user can see what's there and manually import from CapCut's system file picker.

## GitHub Repository Workflow

When the user asks to push a project to GitHub:

### 1. Create the repository (if it doesn't exist)
Use GitHub API with the user's personal access token:
```bash
curl -s -H "Authorization: token <TOKEN>" \
  -d '{"name":"<repo-name>","description":"<desc>","private":false}' \
  https://api.github.com/user/repos
```
Check response for `"name": "repo-name"` and `"html_url"` to confirm.

### 2. Set remote and push
```bash
cd /path/to/repo
git init
git add -A
git commit -m "Initial commit: description"
git remote add origin https://<username>:<token>@github.com/<username>/<repo>.git
git push -u origin main
```
If the default branch is `master`, rename: `git branch -m master main`

### 3. Handle large files (>100MB)
GitHub blocks files over 100MB. Before first push:
```bash
# Remove large files from tracking
git rm --cached path/to/large-file.mp4

# Write a .gitignore
echo "*.mp4
*.ogg
*.mp3
video-samples/
" > .gitignore
git add .gitignore && git commit -m "Add gitignore"

# If large file was already committed, rewrite git history:
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch 'path/to/large-file.mp4'" \
  --prune-empty --tag-name-filter cat -- --all

# Then force push
git push -u origin main --force
```
**PITFALL:** `git filter-branch` rewrites history. The next push must use `--force`.

### 4. Verify
Check the repo at `https://github.com/<username>/<repo-name>`.

- **CRITICAL — -shortest pitfall:** NEVER use ffmpeg `-shortest` when combining long video (4+ min) with short voiceover (1.5 min). It truncates video to audio length. Always omit `-shortest` and let video play full length with audio ending naturally.
- **PixVerse daily quota / model switching:** HTTP 402 from Nous Portal after ~6-8 PixVerse clips/day. Switching models via `hermes config set video_gen.model` does NOT take effect mid-session — the tool caches the model at session init. Use `hermes tools` interactive TUI to switch, or start a new session.
- **TTS use with Edge:** Edge TTS requires BOTH `tts.provider: edge` AND `tts.use_gateway: false`. Without `use_gateway: false`, the tool silently fails with "No audio was received."
- **TTS caps:** OpenAI TTS hard limit = 4096 chars. Input is auto-truncated (no error shown) — if you pass 5307 chars, the last ~1200 chars are silently dropped. Always split into chunks under 3800 chars at SENTENCE boundaries before calling `text_to_speech`.
  ```python
  text = open('script-VO.txt').read()
  split_at = text.rfind('. ', 3500, 3900)  # find last sentence break
  chunk1 = text[:split_at+1]
  chunk2 = text[split_at+1:]
  ```
  **Scripts under ~4000 chars can fit in one TTS call** — check before splitting. Videos #3 and #4 fit in single chunks.
- **Video gen backend:** MUST select via interactive `hermes tools` TUI (one-time setup). CLI-only enable (`hermes tools enable video_gen`) is NOT sufficient.
- **Bulk clip gen:** Can call `video_generate` 4× per turn in parallel. 30-40 clips takes ~8-10 rounds.
- **TTS voice extraction:** `grep '^\\\\*\\\\*VO:\\\\*\\\\*' script.md | sed 's/^\\\\*\\\\*VO:\\\\*\\\\* *//' > VO.txt`
- **Split by sentence:** when splitting TTS, find the last `. ` before 3800 chars — don't split by bytes (breaks words).
- **Cron schedule format:** Use 5-field cron expressions (`0 7 * * 2` for Tuesday 7am, `0 7 * * 4` for Thursday 7am). "every tuesday 7am" fails.
- **75% of finance niche traffic** comes from YouTube Search, not Suggested — titles and SEO matter more than retention.
- **CPM $28-48** is advertiser demand; actual RPM is typically 40-60% of CPM.
- **Video URLs from FAL expire** — download or cache locally if re-use is needed later.
- **`execute_code` limitation:** `video_generate`, `text_to_speech`, and `image_generate` are NOT importable from `hermes_tools`. Must call them as top-level tools.
- **Parallel clip download on Android (interactive mode):** Use `terminal(background=True, notify_on_complete=True)` with 4 concurrent `curl` per batch. Each batch takes ~10-15s. A 22-clip video downloads in ~1 minute.
- **Sequential clip download (cron mode):** Background/parallel terminal is blocked in cron jobs. Download clips one-by-one via foreground `terminal(command="curl -sL url -o path", timeout=30)`. Batch up to 4 per assistant turn for concurrent execution.
- **ffmpeg concat for TTS:** The `concat:` protocol (`ffmpeg -i "concat:file1|file2"`) does NOT expand `~` — it silently fails with "Error opening input". Always use full absolute paths with `-filter_complex concat=n=2:v=0:a=1` instead.
- **Android scoped storage blocks audio writes:** TTS .mp3/.ogg files CANNOT be `cp`'d into `/storage/emulated/0/Movies/` — returns "Operation not permitted". User must import audio in CapCut manually from `~/australia-channel/audio/`. Video clip .mp4 files CAN be written to Movies/ via curl or cp.
