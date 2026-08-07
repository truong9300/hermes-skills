---
name: content-creation
description: "Class-level umbrella for content creation workflows — YouTube niche research, AI video production, script writing, thumbnail design, sticker book / paper doll content, documentary production (incl. Japanese), and publishing automation."
version: 2.5.0
author: Hermes Agent
---

# Content Creation

Umbrella skill for AI-assisted content creation workflows. Sub-skills and reference files provide domain-specific detail.

## Child Skills

| Skill | Domain |
|-------|--------|
| `vox-video` | VOX-style explainer videos, Cairo/Pillow render + ffmpeg, YouTube frame clone, paper cutout style, MC host overlay, kinetic typography (16:9 landscape cho US market), YouTube video clone (giữ hình gốc + đổi giọng Nam Minh TTS) |
| `vox-story-free` | Pipeline video kể chuyện ảnh tĩnh dạng VOX: segment script, edge-tts, matplotlib chart, Ken Burns, karaoke, logo. $0. |
| `youtube-video-review` | Review YouTube từ video gốc: 13 frame 854x480 + chart phân tích + karaoke + logo hổ. $0. |
| `web-to-video-news` | Tin tức từ web → video tiếng Việt: web_extract → tóm tắt → Nam Minh TTS → Pexels/stock frame. $0. |
| `youtube-niche-australia-finance` | Australian personal finance faceless YouTube channel |
| `youtube-niche-sticker-book` | Sticker book / paper doll dress-up faceless YouTube channel (English/global, AI character gen + ffmpeg assembly, 5+ min format) |

## Reference Files

| File | Content |
|------|---------|
| `references/sticker-book-niche.md` | Sticker book / paper doll dress-up market research (English/global focus), CPM data, AI production workflow, COPPA strategy |
| `references/sticker-book-niche-asia.md` | Sticker book / dress-up YouTube niche across 5 Asian markets (Japan, Indonesia, Thailand, India, Korea). Country CPM tables, top channels, sub-niche heatmap, Japan 2026 3D bubble sticker craze |
| `references/llm-router.md` | Free LLM model proxy — zero-dependency OpenAI-compatible router across Gemini (free), Groq (free), DeepSeek (cheap). Auto-fallback on rate limits. |
| `references/hidden-japan-documentary-notes.md` | Hidden Japan series production notes: completed 4-video $0 run, Pexels stock pipeline, FAL vs Nous pricing, Japanese TTS tips. |
| `references/nous-portal-balance-check.md` | Quick CLI method to check Nous Portal credit balance without the browser (Python one-liner). |
| `references/youtube-keyword-research.md` | 7-step keyword research workflow (Thanh Hải method) — format-transfer strategy, prompt templates for script analysis, keyword clustering, SRT-to-image-prompt pipeline. |
| `references/youtube-ai-pipeline-2026.md` | Full YouTube AI production pipeline 2026: topic research → format win → script framework → TTS + SRT → image gen → video edit → upload + SEO. |
| `references/whisper-word-timing.md` | OpenAI Whisper word-level timing for karaoke subtitles: install, implementation, performance benchmarks on CPU VPS, map words to scenes. |
| `references/free-image-generation.md` | Free image generation options: Gemini API (500/day free, 429 handling, base64 extract), Google FLow subscription status (not free), Playwright Google login pattern for auth-required services. |
| `references/telegram-bot-polling.md` | Standalone Telegram polling script for Hermes on restricted VPS (single port, no public webhook). Bypasses gateway polling conflict, responds via DeepSeek with Hermes identity. |
| `scripts/llm-router.py` | Runnable implementation of the LLM Router. Start: `python3 scripts/llm-router.py` |
| `scripts/pexels_download.py` | Free Pexels stock video downloader (needs PEXELS_API_KEY). Skips >200MB clips. |
| `scripts/assemble_stock.py` | Assemble Pexels clips + edge-TTS into a documentary video (scale-to-1080p, 1.5x slow-mo). Run: `python3 assemble_stock.py <2|3|4>` |

## 🔒 Safe Format-Transfer Strategy (Copyright-Safe Competitor Analysis)

**Discovered July 2026:** The safest way to leverage competitor video ideas without copyright risk.

### Workflow
1. **Watch competitor video** → extract key IDEAS and DATA (not script or clips)
2. **Write original script** in target language (English for US market) — your own words, your own commentary  
3. **Format as "Reacting to Comments"** — frame the competitor's topic as viewer comments, then give your own take  
4. **Visual:** Comment box (simulated social media post) + reaction text + MC host — 100% original Cairo render
5. **Do NOT use any frames from competitor video** — all visuals are Cairo-generated

### Why This Is Safe
| Risk factor | Mitigation |
|-------------|-----------|
| Copyright infringement | 0% of competitor content used — no frames, no clips |
| Inauthentic content | Original script + original commentary per video |
| YMYL finance risk | Disclaimer + educational tone + no specific advice |
| Viewer value | Unique perspective on trending topic — not a rehash |

### Example (from session)
- Source: Vietnamese finance video "Anh Ba Tài Chính — 2 tỷ đồng"  
- Output: English "Reacting to Dangerous Money Mindsets" (3:07 min)
- Result: 100% original content, same topic, no copyright risk

### Alternative: Hybrid Stock Video Pipeline
For better visuals without copyright risk, use **Pexels free stock videos + ffmpeg drawtext overlay** instead of Cairo render. See `references/hybrid-stock-video-pipeline.md` for the complete approach: Puppeteer stealth → download Pexels CC0 footage → ffmpeg drawtext text overlay → edge-tts TTS. Much faster than Cairo, professionally visual, still 100% safe.

The "Reacting to Comments" format works with BOTH Cairo and stock video approaches. Pick based on desired visual quality vs production time.

## Common Patterns Across ALL Content Work

### Niche Research (multi-country, all formats)
Always research **3 dimensions** per niche:
1. **Demand** — search volume, CPM, audience size
2. **Competition** — number and quality of existing channels
3. **AI-fit** — how easily the content can be produced faceless

Use `delegate_task` to research multiple markets in parallel (up to 3 subagents).

### CPM Benchmarks by Country (2026)
| Country | Relative CPM | Kids Content Est. | Sticker ASMR (not COPPA) Est. |
|---------|:-----------:|:-----------------:|:----------------------------:|
| US/English | 85-100% | $0.50-3 | **$2.50-6.00** |
| UK | 85-100% | $0.50-3 | $2.00-5.00 |
| **Japan** | **55-75%** | **$1.00-5.00** | **$2.50-7.00** |
| South Korea | 35-55% | $0.30-1.50 | $0.90-2.80 |
| Brazil | 20-40% | $0.20-1.00 | $0.50-2.00 |
| Thailand | 10-18% | $0.30-1.50 | $0.60-2.00 |
| Vietnam | 8-18% | $0.15-0.60 | $0.40-0.90 |
| Indonesia | 10-20% | $0.20-0.60 | $0.50-1.00 |
| India | 10-30% | $0.10-0.25 | $0.50-1.50 |

**PITFALL — Made for Kids / COPPA:** If content is marked "Made for Kids", CPM drops 50-70% via COPPA (no targeted ads). Strategy: position sticker/ASMR content as "relaxing / satisfying" for a general audience (including adults). Titles like "Satisfying Sticker Book ASMR" instead of "Sticker Book for Kids".

**PITFALL — Kids RPM floor:** In very low-CPM markets (India, Indonesia), actual kids RPM can be as low as $0.10-0.25/1k views. Always run a 0.2-0.4× CPM multiplier before projecting revenue. 1M views in India = ~$100-250, not $770+.

### ⚠️ CRITICAL — TUYỆT ĐỐI CẤM DÙNG DỊCH VỤ TRẢ PHÍ 🚨

**Quy tắc cứng cho user này: KHÔNG gọi bất kỳ tool/API nào tốn $ mà không hỏi trước.** Bao gồm:
- `video_generate` (PixVerse, LTX, FAL) — cấm tự động
- `image_generate` (FLUX) — cấm tự động
- `text_to_speech` Hermes tool — cấm (dùng edge-tts Python trực tiếp)
- Bất kỳ FAL/Replicate/OpenAI/Google API nào có phí

**Khi Pexels API lỗi (403, hết key):**
- KHÔNG chuyển sang AI gen video. Dùng yt-dlp tải video YouTube gốc → trích frame làm nền (xem `vox-video` skill → "YouTube Video Clone" section)
- Hoặc dùng ảnh Pexels tĩnh + ffmpeg zoom/pan (download từ web browser)
- Hoặc nền paper texture / gradient tối + Cairo text overlay
- Nếu không có giải pháp free → BÁO user trước khi dùng paid

### ⚠️ Video Generation Pricing: FAL vs Nous Portal

Two pricing tiers exist. Know which one you're on.

| Model | Nous Portal (subsidized) | FAL Direct (real price) |
|-------|:-----------------------:|:-----------------------:|
| **PixVerse V6** (720p) | ~$0.0053/clip | **$0.045/s** → $0.45 for 10s |
| **LTX 2.3** | ~$0.0017/clip | **$0.06/s** → $0.60 for 10s |
| **Seedance 2.0** | ~$0.0147/clip | Not listed on FAL pricing page |

**PITFALL — Never quote Nous Portal prices as FAL prices.** Subsidized rates are ~85× cheaper. A $10 FAL top-up buys ~22 PixVerse clips (10s each), not 1887. Budget accordingly. FAL error: "User is locked. Reason: Exhausted balance. Top up at fal.ai/dashboard/billing."

### Free Video Alternatives (When Credits Run Out)

**⚠️ Meta.ai is DEAD (Jul 2026)** — the free AI video generator at meta.ai/ai-video-generator no longer works (403 / page dead). Do NOT recommend it.

**✅ Pexels API is the reliable free source** — programmatic download of royalty-free stock footage. Works from Termux with a free API key. See `scripts/pexels_download.py` + `scripts/assemble_stock.py`. Key quirk: **urllib needs a `User-Agent` header or it gets HTTP 403** (curl sends UA automatically, which is why curl works but urllib fails). Pattern:
```python
req = urllib.request.Request(url, headers={
    "Authorization": PEXELS_KEY,
    "User-Agent": "Mozilla/5.0 (compatible; PexelsDownloader/1.0)"
})
```
Pick HD clips (≥1280px wide), skip files >200MB (a single 8K clip balloons concat to 1.9GB).

Other options (less reliable from Termux, but useful):
- **Pixabay / Mixkit CDN** — direct download URLs return 403/404 from Termux (hotlink protection). Use their APIs if available, not raw CDN links.
- **Kaggle** — 30h/week free T4 GPU, **does not out session** like Colab. Ideal for running LTX 2.3 / CogVideo models. See `templates/kaggle-ltx23-anime.ipynb`.
- **Hailuo AI / Kling AI** — Free tier credits for new accounts (web UI, manual).
- **YouTube Audio Library** — Free background music and sound effects.

### 🥇 Kaggle GPU: The Stable Alternative to Colab

| Feature | Colab Free | Kaggle Free |
|---------|-----------|-------------|
| GPU | T4 (~4h runtime) | T4 x2 (**30h/week**) |
| Session timeout | ~4h, auto-out | Stable, no out if active |
| Model storage | Reset on out | Persists in /kaggle/working |
| Setup effort | Every session | Once (notebook persists) |

**Works with:** LTX 2.3, CogVideo, AnimateDiff, diffusers-based models

**📁 Notebook:** `templates/kaggle-ltx23-anime.ipynb` — ready-to-use LTX 2.3 anime video generator for Kaggle. Just upload to Kaggle, set GPU accelerator, run all.

**Workflow:**
1. Take the notebook, upload to [kaggle.com](https://kaggle.com) → Create → New Notebook → File → Import Notebook
2. Settings → Accelerator → GPU T4 x2
3. Cell → Run All (~5-10 min first run for model download)
4. Edit prompt in Cell 4 → re-run to generate
5. File browser → download .mp4
6. Post-process with ffmpeg (resize 9:16 for Shorts, add voice/music)

**PITFALL — Kaggle API key is optional.** User only needs the browser to upload and run. If automating via CLI, they need `~/.kaggle/kaggle.json` (from Account → Create API Token).

**🎬 Free Anime-Specific Video Generation (web-based, no credits):**

| Service | How it works | Limits |
|---------|-------------|--------|
| **Hugging Face Spaces** (search "LTX Video" or "CogVideo") | Free LTX 2.3 / CogVideo inference in browser | Request queue, rate-limited, no watermark |
| **DomoAI** (domoai.app) | Text/image → anime-style video | Watermark, daily free limit |
| **PixAI** | Free daily credits, anime-specialized | Web UI only, limited daily credits |
| **Google Colab** (free T4) | Run LTX 2.3 / AnimateDiff in notebook | Runtime timeout (2-4h), must code yourself |
| **Replicate** | Free trial credits on signup | One-time trial, then paid |
| **Kling 1.0** | Free daily login credits | 1-2 videos/day, web UI |

All of these require a browser — they cannot be scripted from Termux. Use them when the user is open to using their phone/computer browser rather than automated pipeline.

**Stock assembly differs from AI-clip assembly:** stock clips are already 5-36s (not 1s), so you EXTEND with slow-mo (factor 1.5) rather than freeze-frame. Always `-vf scale=1920:1080:force_original_aspect_ratio=decrease,pad=...` so mixed resolutions concat cleanly. See `scripts/assemble_stock.py`.

**PITFALL — Broken framerate from slow-mo:** The `setpts=1.5*PTS` slow-mo step outputs variable/odd framerate. If the FINAL mux does NOT force `-r 30 -vsync cfr`, `ffprobe` reports **35250s / 0.02 fps** — a corrupted file (looks fine by size, unwatchable). Symptom: `ffprobe ... format=duration` → `35250.133333`. Fix: add `-r 30 -vsync cfr` to the final encode. Re-encode recovers a broken file: `ffmpeg -y -i broken.mp4 -r 30 -vsync cfr -c:v libx264 -crf 23 -c:a aac -ar 44100 fixed.mp4`. Always verify duration is sane after.

### Free TTS: Edge TTS

When OpenAI TTS credits are depleted or when targeting non-English markets, use **Edge TTS** — completely free, no API key, quality on par with OpenAI for major languages.

### Free LLM API Router

When API costs for the language model itself are a concern, use the **LLM Router** (`scripts/llm-router.py` + `references/llm-router.md`) — a zero-dependency proxy that chains free/cheap providers with auto-fallback:

1. **Gemini** (60 rpm, free) → 2. **Groq** (30 rpm, free) → 3. **DeepSeek** ($0.14/M tok, cheap)
On rate-limit or error, it auto-falls through the chain so you never hit a hard paywall.

**Integration with Hermes:**
```yaml
# config.yaml
model:
  provider: custom:llm-router
  base_url: http://localhost:8080
```

**Setup (only need one key to start):**
1. Get a Gemini API key at aistudio.google.com/apikey
2. `export GEMINI_API_KEY=...`
3. `python3 scripts/llm-router.py`
4. Point anything at `http://localhost:8080/v1`

**Setup:**
```bash
pip install edge-tts
hermes config set tts.provider edge
hermes config set tts.use_gateway false   # REQUIRED — edge is local, must disable gateway
```

**PITFALL — use_gateway:** Edge TTS silently fails with "No audio was received" if `tts.use_gateway` is `true`. Always set `use_gateway: false`.

**Japanese Voices:**

| Voice | Name | Best for |
|-------|------|----------|
| 🇯🇵 Nanami (female) | `ja-JP-NanamiNeural` | Documentary, narration, elegant content |
| 🇯🇵 Keita (male) | `ja-JP-KeitaNeural` | News, explanation, serious content |

Use `rate='-10%'` for documentary pacing (slower, more natural).

```python
import asyncio, edge_tts
text = open('script.txt', encoding='utf-8').read()
tts = edge_tts.Communicate(text, 'ja-JP-NanamiNeural', rate='-10%')
asyncio.run(tts.save('output.ogg'))
```

**English Voices:**

| Voice | Name | Best for |
|-------|------|----------|
| 🇺🇸 Jenny (female) | `en-US-JennyNeural` | Warm, friendly — sticker/dress-up content |
| 🇺🇸 Guy (male) | `en-US-GuyNeural` | Narration, educational |
| 🇬🇧 Sonia (female) | `en-GB-SoniaNeural` | British documentary |

**Vietnamese (Nam Minh — ưu tiên cho user này):**

User dùng `vi-VN-NamMinhNeural` (male, edge-tts) làm giọng chính. **KHÔNG dùng OpenAI TTS** — edge-tts Nam Minh đủ chất lượng, free 100%.

| Voice | Name | Cách dùng |
|-------|------|-----------|
| 🇻🇳 Nam Minh (male) | `vi-VN-NamMinhNeural` | `edge-tts --voice vi-VN-NamMinhNeural --file script.txt --write-media out.mp3` |
| 🇻🇳 Hoai My (female) | `vi-VN-HoaiMyNeural` | Backup nếu Nam Minh lỗi |

**PITFALL:** Edge TTS Python API (`Communicate().save()`) timeout >~150 Vietnamese syllables trên Termux ARM64. **Fix:** dùng edge-tts CLI hoặc chunk ~700-800 chars.

### Audio Concat (Long TTS)
When TTS is split into parts (edge has no practical limit but splits are safer for long scripts):

```bash
ffmpeg -y -i part1.ogg -i part2.ogg -filter_complex "[0][1]concat=n=2:v=0:a=1" -c:a aac full.m4a
```

### Content Classes

#### Class A: Documentary / Education (e.g. Hidden Japan, Australia Finance)

**Format:** 8-10 min, English or localized, voiceover-driven, clip assembly.

**Workflow:**
1. **Script** — Write with `[VISUAL:]` and `**VO:**` sections per scene
2. **VO extract** — `grep '^\*\*VO:\*\*' script.md | sed 's/^\*\*VO:\*\* *//' > VO.txt`
3. **TTS** — Edge TTS (free, see above) for Japanese/English; `vi-VN-NamMinhNeural` for Vietnamese (KHÔNG dùng OpenAI TTS)
4. **Video clips** — Gen 10-12 PixVerse clips OR use free stock footage (Pexels API — `scripts/pexels_download.py`) OR Hailuo/Kling free tier. (Meta.ai is dead — do not use.)
5. **Clip extension** — Each PixVerse clip is 1s. Extend with slow-mo + freeze frame:
   ```bash
   ffmpeg -y -i input.mp4 -vf "setpts=4*PTS,tpad=stop_mode=clone:stop_duration=18" -c:v libx264 -crf 26 output.mp4
   ```
   Result: 1s clip → 22s (4s slow-mo + 18s freeze)
6. **Concat 12 clips** — Simple concat (no xfade for >4 clips — too complex for ffmpeg filter chain):
   ```bash
   for f in ext_*.mp4; do echo "file '$PWD/$f'" >> concat.txt; done
   ffmpeg -y -f concat -safe 0 -i concat.txt -c copy combined.mp4
   ```
7. **Add TTS** — NEVER use `-shortest`:
   ```bash
   ffmpeg -y -i combined.mp4 -i tts-full.m4a -c:v copy -c:a aac -map 0:v:0 -map 1:a:0 final.mp4
   ```
8. **Duration check:** 12 clips × 22s = 264s ≈ 4.4 min. Audio is 60-120s. Remaining ≈3 min is silent (add background music).

**Japanese documentary workflow:**
1. Write script in English first
2. Translate to Japanese (natural documentary style, です/ます form)
3. Edge TTS with `ja-JP-NanamiNeural`, `rate='-10%'`
4. Split at sentence boundaries around 800 chars if needed
5. Concat audio parts, add to video WITHOUT `-shortest`

### Script structure: Hook (30s) → Context (90s) → Explanation (90s) → Breakdown (120s) → Action (90s) → Myths (90s) → Outro (60s)

#### vox-story-free Pipeline
See the `vox-story-free` child skill for a complete VOX-style image-narration video pipeline: segment script, generate FLUX images + matplotlib animated charts per scene, edge-tts voice, word-based timing, Ken Burns effect, subtitles, logo overlay. Supports animated line/bar/bar_race charts via `scripts/chart.py`, and object cutout+composite via `scripts/cutout.py`.

#### Class B: Sticker Book / Paper Doll Dress-Up (kids/ASMR/toy niche)
See `youtube-niche-sticker-book` child skill for the complete PIL composite production workflow.

#### Class D: TikTok Affiliate (Vietnamese, Shop Products)

**Format:** 15-20s vertical (540×960 → scaled to 1080×1920), fast-paced, product-focused.

**Workflow:**
1. **Product discovery** — Pipiads top ads, TikTok Creative Center, or user-provided link
2. **Product image** — TikTok og:image CAPTCHA bypass (see ref), or FLUX generation
3. **Background** — Pexels stock video (free) for motion; or product image with zoom/ken burns effect
4. **Script** — Hook (3s) → Problem (4s) → Solution (5s) → Features (4s) → CTA (4s)
5. **Voice** — Edge TTS `vi-VN-NamMinhNeural` (free, Vietnamese male)
6. **Cairo render** — Title bar + karaoke subtitles + product overlay + CTA button + progress bar
7. **ffmpeg** — Scale to 1080p, compress to <10MB

**CRITICAL user preference:** NEVER include price. Use "LINK Ở BIO" or "MUA NGAY" instead. Prices change too frequently for affiliate content.

**Prohibited:** "CHỈ 99K", "GIẢM GIÁ", "SALE" — any absolute price display.

#### Class E: Karaoke (Music + Lyrics)

**Format:** Variable duration (3-7 min typical), vertical, lyric-focused.

See `references/karaoke-video-pipeline.md` for complete guide.

**Key differences from voice-over content:**
- No TTS — music is the sole audio track
- Lyrics are the PRIMARY visual element (centered, not bottom)
- Word timing via **Whisper word-level timestamps** (precise ±0.05s) or equal partition fallback. See `references/whisper-word-timing.md`.
- Render time scales with duration (7 min → ~1.5h on 2GB VPS)
- **PITFALL:** Whisper transcription quality drops for music with vocals; use instrumental tracks for best results

**Format:** 60s vertical (1080x1920), faceless, dark background + text overlays. Two visual tiers:

| Tier | Visual | Cost/short | Batch (5) |
|:----:|--------|:----------:|:---------:|
| 🆓 **Free** | Solid darkblue + drawtext (color source) | $0 | $0 |
| 💰 **Premium** | **PixVerse V6 background** ($0.0053/clip) + drawtext overlay | $0.0053 | $0.0265 |

**Voice:** edge-tts en-US-JennyNeural (warm US female, free, no API key). For AU English use en-AU-NatashaNeural.

**Target words:** transition words, commonly mispronounced words (comfortable, clothes, vegetable), words with /th/ sounds.

**Script:** 10 short lines across 50-60s (hook → word → pronunciation → meaning → example → tip → stress → practice → closing).

**PixVerse background assembly (premium tier):**
- Generate 9:16 540p clips via video_generate (actual output: 1024x576 landscape — aspect ratio is advisory, not enforced)
- Scale + PAD to fit 1080x1920: `scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2` — do NOT crop, crop of 1920 from 576 fails
- Apply `colorbalance=rs=-0.3:gs=-0.2:bs=-0.1` to darken bg for text readability
- Loop 10s clip with `-stream_loop 5` to cover TTS duration (12-15s)
- PixVerse clips are video-only (no audio stream) — map TTS as sole audio: `-map '[v]' -map '1:a'`

**Key pitfalls on Termux (verified in production):**
- Vietnamese diacritics need explicit `fontfile=DejaVuSans.ttf`
- Percentage sign `%` in drawtext causes **exit 234** — spell out "percent"
- PixVerse clips are video-only (no audio) — never try `amix` without adding `anullsrc`
- `fontcolor=#RRGGBB` fails — use `0xRRGGBB` or named colors (white, yellow)
- Multi-word text in drawtext needs spaces escaped — safest: use single words

See `references/english-learning-shorts.md` for full format template.

#### Class F: YouTube Video Clone (Audio Replacement)

**Format:** Bất kỳ độ dài, giữ nguyên hình gốc, thay audio bằng TTS khác.

**Trigger:** User nói "clone video này, chỉ đổi giọng namminh" hoặc gửi link YouTube + yêu cầu thay giọng.

**Workflow:** Xem `references/youtube-video-clone-audio-replacement.md`

**Pipeline tóm tắt:**
1. `yt-dlp` tải video gốc (360p/480p)
2. `youtube-transcript-api` lấy transcript (tiếng Việt)
3. Làm sạch script (xoá `[âm nhạc]`, chuẩn hoá whitespace)
4. Tách chunk ~700-800 chars (vì edge-tts Python timeout >150 âm tiết)
5. `edge-tts --voice vi-VN-NamMinhNeural` gen từng chunk
6. `ffmpeg concat` gộp các chunk
7. `atempo` stretch audio khớp video gốc
8. `ffmpeg -c:v copy -map 0:v -map 1:a` thay audio
9. Upload lên uguu.se hoặc tmpfiles.org (khi uguu 502/timeout)

**$0 phí**, không cần GPU/VPS — chạy trên Termux Android.

**CRITICAL PITFALLS:**
- Edge TTS Python API timeout >~150 Vietnamese syllables trên Termux ARM64 → dùng edge-tts CLI, chunk 700-800 chars
- atempo chỉ hoạt động trong [0.5, 2.0]; chain filter nếu cần
- Xác nhận transcript có sẵn tiếng Việt trước khi tải video

### ⚠️ YouTube Policy 2026 — Cập Nhật Tháng 7

**Thay đổi chính (July 15, 2025 → enforcement 2026):** YouTube đổi tên "repetitious content" → **"inauthentic content"**. Phạt ở cấp CHANNEL, không còn cấp video.

### 3 Category Rủi Ro Mới (July 2026 clarification)

| Category | Mô tả | Ví dụ |
|----------|-------|-------|
| **Generic/Repetitive** | Template-replicable, low educational value, minimal commentary | AI slideshow + scrolling text, cùng cấu trúc mỗi video |
| **Unsatisfying/Off-Putting** | Emotionally manipulative, shock-based, interchangeable stories | Công thức cảm xúc rập khuôn, AI clip incoherent |
| **⚠️ AI Persona as Human Expert** | Synthetic presenter giả làm chuyên gia tài chính/sức khoẻ/pháp lý/chính trị | **Đây là nguy hiểm nhất cho finance faceless** |

### 🔴 Finance YMYL — Rủi Ro Đặc Thù

Finance là **YMYL** (Your Money or Your Life) — YouTube áp dụng tiêu chuẩn cao nhất:

| Hành vi | Hậu quả |
|---------|:-------:|
| AI voice nói "tôi khuyên bạn đầu tư vào X" | 🔴 **Demonetize** — persona giả chuyên gia |
| AI persona tự xưng "chuyên gia tài chính" | 🔴 **Channel-wide demonetization** |
| Đưa ra lời khuyên cụ thể về cổ phiếu/ETF | 🔴 **YMYL violation** |
| Giải thích kiến thức trung tính (không khuyên) | 🟢 An toàn |
| Disclaimer "this is not financial advice" | 🟢 Giảm rủi ro |

**Cách an toàn cho finance faceless:**
- ✅ **KHÔNG đưa ra lời khuyên** — chỉ giải thích cách hoạt động
- ✅ **Disclaimer rõ ràng** đầu mỗi video + description
- ✅ **Narrator không phải chuyên gia** — AI voice là người dẫn chuyện, không phải advisor
- ✅ **Format variation** — xen kẽ Top 10, phân tích, giải thích, so sánh
- ✅ **AI disclosure** bật trong YouTube Studio
- ✅ **Original analysis** — thêm commentary, không chỉ đọc số

### Case Studies Demonetization 2026

| Kênh | Scale | Lý do |
|------|:-----|-------|
| Bible Stories | 588K subs, ~$30K/tháng | Public-domain re-read, AI voice, stock visuals → channel-wide demonetization |
| True crime channel | 83K subs | AI stories giả làm án mạng thật → **xoá sổ** |
| AI kids channel | ~$4.25M/năm (báo cáo) | MFK AI character mill → pulled early 2026 |
| 16 channels wave | 35M subs, 4.7B views | Mass-produced content → xoá toàn bộ |

### 3 Mandatory Protections

1. **Disclosure** — YouTube Studio → "Altered or synthetic content" (free, 2 min, no RPM impact)
2. **Format variety** — never let every video share the same intro/voice/stock-clip template
3. **Original research** — don't just read a wiki script; add analysis, unique angle, or fresh data

## 🎯 YouTube Algorithm 2026 — Ranking Factors

### 5 Core Ranking Signals
| Factor | Weight | What it means |
|--------|:------:|---------------|
| **Predictive Retention** | 🔥 Highest | AI predicts if viewer will finish the video |
| **Viewer Journey** | 🔥 Very High | Does this video lead to another video on the same channel? |
| **Watch Time + Session** | 🔥 High | Total minutes watched + time viewer stays on YouTube |
| **CTR** | ⚡ Medium | Thumbnail click rate — target >5% |
| **Engagement** | 🔵 Low | Likes, comments, shares (more important for Shorts) |

### 3-Stage Recommendation Pipeline
1. **Test (1-24h):** YouTube sends to a small group → measures CTR + retention
2. **Expand (1-7d):** Wider audience → measures watch time + session + engagement
3. **Viral (7d+):** Broad distribution if metrics hold

### Platform-Specific Differences
| Surface | Primary Driver |
|---------|---------------|
| **Homepage** | Personalization > Recent performance > Freshness |
| **Suggested** | Topic relevance > Performance |
| **Search** | Keyword match > View count > Authority |
| **Shorts** | Completion rate > Replay rate > Swipe-away rate |

### CTR Benchmarks
| CTR | Rating |
|-----|:------:|
| < 2% | Poor |
| 2-5% | Average |
| 5-10% | Good |
| > 10% | Excellent |

### What the Algorithm Does NOT Care About
- ❌ Subscriber count (no direct influence on recommendations)
- ❌ AI vs human content (only viewer satisfaction matters)
- ❌ "Premium" topics (only engagement data matters)

## 📊 RPM Data 2026 (Verified)

| Niche | RPM | Competition | AI Faceless Fit |
|-------|:---:|:-----------:|:---------------:|
| **Personal Finance / Investing** | $14-38 | 🟡 Moderate | ✅ High |
| **AI Tools & Tutorials** | $8-15 | 🟢 Low | ✅ Very High |
| **Make Money Online** | $10-25 | 🟡 Moderate | ✅ High |
| **Luxury / Wealth** | $12-18 | 🟢 Low | ✅ High |
| **Health & Wellness** | $10-18 | 🟡 Moderate | ✅ Medium |
| **True Crime Documentary** | $8-12 | 🔴 High | ✅ Medium |
| **Nature / Wildlife** | $5-8 | 🟢 Low | ✅ Very High |
| **History / Education** | $8-12 | 🟢 Low | ✅ Very High |
| ❌ Music Relax / ASMR | $0.50-2.50 | 🔴 Extreme | ✅ High (but avoid) |
| ❌ Gaming | $2-5 | 🔴 Extreme | ⬜ Low |

### Strategy: Hyper-Niche Finance (2026 winner)
Broad finance is saturated. Win with **hyper-specific** sub-niches:
- "Đầu tư $500 khi suy thoái"
- "Roth conversion ladder" / "ISA của UK" / "TFSA của Canada"
- "Thuế theo từng nước" — cạnh tranh mỏng hẳn

### AI Tools Niche (fastest growing 2026)
Don't make generic "AI news" recaps. Slice by **use-case**:
- "AI tools for designers"
- "AI for lawyers / accountants / real estate agents"
- Affiliate commissions: 20-40% recurring

## 🔍 Keyword Research Pipeline

### 7-Step Workflow
See `references/youtube-keyword-research.md` for the full guide including:
- Format-transfer strategy (copy format from niche A → apply to niche B)
- Prompt templates for Claude/DeepSeek script analysis
- SRT-to-image-prompt conversion pipeline
- Validation checklist before committing to a topic

### Core Principle
> **Copy the FORMAT, not the CONTENT.**
> Find a winning format in niche A, then apply it to niche B.

## 🎬 Full YouTube AI Pipeline (Thanh Hai Method)

See `references/youtube-ai-pipeline-2026.md` for the complete 7-step production workflow:
1. Find topics & keywords
2. Find winning formats
3. Analyze viral scripts → build framework
4. Create voice (Edge TTS free) + SRT
5. Generate images (FLUX/DeepInfra) + video (Pixverse)
6. Edit & assemble (Cairo/ffmpeg or CapCut)
7. Upload + SEO + thumbnail

## Cron Publishing Schedule
Remind the user 2x/week using 5-field cron expressions:
- Tuesday: `0 7 * * 2`
- Thursday: `0 7 * * 4`

## All Sub-skills

- `youtube-niche-australia-finance` — Complete 10-video series workflow: research, scripts, TTS, PixVerse clips, thumbnails, Android delivery, and cron reminders for Australian personal finance YouTube channels.
| `vox-story-free` | Pipeline video kể chuyện ảnh tĩnh dạng VOX — segment script, gen ảnh FLUX, edge-tts, Ken Burns render, subtitle. Free 100% (trừ ảnh FLUX ~$0.02/image). |
| `youtube-niche-sticker-book` | Complete workflow for AI-generated sticker book / paper doll dress-up channel: character design (Flux), PixVerse V6 clip generation, ffmpeg assembly with slow-mo+freeze, TTS voiceover, COPPA strategy, market research, and revenue projections for English/global market. Uses PIL composite with vector hand cursor (pixel-perfect sticker placement). |

## Reference Files

| File | Content |
|------|---------|
| `references/sticker-book-niche.md` | Sticker book / paper doll dress-up market research (English/global focus), CPM data, AI production workflow, COPPA strategy |
| `references/sticker-book-niche-asia.md` | Sticker book / dress-up YouTube niche across 5 Asian markets (Japan, Indonesia, Thailand, India, Korea). Country CPM tables, top channels, sub-niche heatmap, Japan 2026 3D bubble sticker craze |
| `references/english-learning-shorts.md` | Faceless 60s English learning shorts for Vietnamese learners: format template, TTS script structure, edge-tts Jenny voice, ffmpeg assembly with drawtext, word selection criteria, and Termux-specific pitfalls (unicode fonts, drawtext escaping). |
| `references/telegram-bot-polling.md` | Standalone Telegram polling script for Hermes on restricted VPS (single port, no public webhook). Bypasses gateway polling conflict, responds via DeepSeek. |
| `references/facebook-auto-posting.md` | Facebook Page auto-posting via Graph API: token management, multi-page strategy, monetization requirements, cron setup, CPM by market. |
| `references/youtube-video-clone-audio-replacement.md` | YouTube video clone: download YT → giữ nguyên hình → thay audio bằng Nam Minh TTS → tempo stretch → upload. $0 phí. |
| `references/vps-ssh-key-setup.md` | SSH key authentication for LowendViet VPS — no password needed for automation, setup steps, copy to new machines |
