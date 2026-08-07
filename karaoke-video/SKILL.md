---
name: karaoke-video
description: >-
  Render a finished karaoke video (MP4, H.264 + AAC) directly from an audio file and lyrics — no browser required. Use whenever the user asks Claude to create/generate/render/export a karaoke video, burn synced lyrics into a video, turn a song + lyrics into a karaoke MP4, make a lyric video, or auto-sync/auto-time/align lyrics to a song — especially when they want it done now in the session rather than by opening the Karaoke Studio web app (index.html) in this repo and recording it manually. Handles untimed lyrics two ways: auto-timing via OpenAI Whisper transcription fuzzy-matched to the given lyrics (accurate), or even auto-pacing across the song's duration (rough). Given an .lrc (including a partially-synced export from the web app), it interpolates around the real timestamps. Also trigger for adding lyrics/subtitles to an existing background video or image, or batch-producing karaoke videos from a folder of songs.
---

# Karaoke Video (CLI / ffmpeg pipeline)

Generates a karaoke-style MP4 — background + lyrics that light up line-by-line
in sync with the music — using `ffmpeg` and an ASS subtitle track, entirely
from the command line. This is the automatable sibling of the **Karaoke
Studio** web app (`index.html` in this repo): the web app is for a human to
manually mark timestamps in a browser and screen-record the result; this
skill is for Claude to produce the finished MP4 directly in one shot,
whether or not the lyrics have been timed yet.

Both tools deliberately share one piece of logic — **auto-pacing untimed
lines** — so a song synced (fully or partially) in the web app behaves
identically here. See "Why ASS karaoke tags" below for the rendering
approach, and `references/troubleshooting.md` if something goes wrong.

**Run `scripts/karaoke_video.py` and `scripts/align_lyrics.py` directly —
don't re-derive their logic from this prose description.** If you're an
agent/tool that can only port this into another language or runtime rather
than shelling out to Python, copy `effective_times()` in
`karaoke_video.py` (and its twin, `effectiveTimes()` in `index.html`)
**verbatim**, and keep the "each line's start is the next real timestamp,
end is the next line's start" convention from `build_ass()` exactly as
written, rather than re-deriving the interpolation/pacing math from this
description. This algorithm has a few easy-to-get-wrong edge cases (which
index owns which anchor, whether an "end" is inclusive of the next line's
start or has its own gap) that look reasonable either way but silently
produce a *constant* line-to-line timing offset if implemented slightly
differently from the reference — the kind of bug that's very hard to
distinguish from "the transcription/alignment is just imprecise" without
comparing against this exact source.

## Before you start

Check the tools this needs are actually available — don't assume:

```bash
ffmpeg -version && ffprobe -version   # must print version info, not "command not found"
python3 -c "import PIL, numpy"        # only required for --bg-preset / --bg-gradient
```

If `ffmpeg`/`ffprobe` are missing, install them (e.g. `apt-get install -y
ffmpeg` on Debian/Ubuntu — if you hit 404s on optional VA-API/VDPAU driver
packages, run `apt-get update` once and retry, then `apt --fix-broken
install`). If `PIL`/`numpy` are missing, `pip3 install pillow numpy` — they're
only needed for the built-in gradient backgrounds, not for `--bg-image` or
`--bg-video`.

`scripts/align_lyrics.py` (Whisper auto-timing, see "Getting real per-line
timing" below) has its own separate, heavier dependency — `pip install
openai-whisper` — and needs outbound internet access to fetch the model
checkpoint on first use. Some sandboxed environments allow package installs
from PyPI but block arbitrary hosts like `openaipublic.azureedge.net`; if
the model download fails with a connection/403 error there while pip itself
worked fine, that's a network policy blocking that specific host, not a
broken install — say so plainly rather than retrying blindly, and fall back
to option 2 or 3 in that section.

## Gather the inputs

You need, at minimum, an audio file and lyrics. Ask the user (or look in the
conversation/repo) for whatever isn't already at hand:

1. **Audio file** — mp3/wav/m4a/etc.
2. **Lyrics**, one of:
   - Plain text, one lyric line per line (a `.txt` file, or just write the
     lines to a temp file yourself if the user pasted them in chat).
   - An `.lrc` file with `[mm:ss.xx]` timestamps — including one exported
     from the Karaoke Studio web app's "Xuất .lrc" button. Partial sync is
     fine; untimed lines in the app's export carry a `[00:00.00]` placeholder
     and are auto-paced here too (see caveat below).
3. **Optional**: title, artist, background (image / video / a gradient
   preset or two hex colors), resolution, font colors.

If the user hasn't specified a background, default to `--bg-preset 1`
(a purple-blue gradient) rather than asking — it always looks reasonable.
Don't block on font/color choices either; only ask if the user's request
implies a specific look ("make it look like our brand colors").

## Run it

```bash
python3 .claude/skills/karaoke-video/scripts/karaoke_video.py \
  --audio "song.mp3" \
  --lyrics "lyrics.txt" \
  --title "Nơi Này Có Anh" --artist "Sơn Tùng M-TP" \
  --bg-preset 1 \
  --out "karaoke_out.mp4"
```

The script prints a small JSON summary on success (duration, line count, how
many lines had a real manual timestamp vs. were auto-paced, resolution, font
used) — read it to sanity-check before telling the user it's done, and to
report if not all lines ended up manually timed.

Full flag reference — run `python3 scripts/karaoke_video.py --help`, or see
the table below for the ones you'll reach for most:

| Flag | Purpose |
|---|---|
| `--lyrics-format {auto,txt,lrc}` | Force parsing mode; auto-detects by file extension |
| `--bg-preset 1-8` | Same 8 gradients as the web app's preset grid |
| `--bg-gradient "#RRGGBB,#RRGGBB"` | Custom two-color diagonal gradient |
| `--bg-image PATH` | Cover-fit photo background, auto-dimmed for legibility |
| `--bg-video PATH` | Cover-fit looping video background |
| `--resolution WxH` | Default `1280x720`; `1920x1080` and `854x480` also common |
| `--base-color` / `--highlight-color` | Unsung / sung line colors (hex) |
| `--font "Font Name"` | Must be installed & visible to `fc-list`; auto-picks a sane default otherwise |
| `--offset SECONDS` | Shift all timing earlier/later, same as the app's "bù giờ" slider |
| `--intro SECONDS` | Instrumental lead-in length. Only matters for auto-paced/untimed lines -- without it, a song with a real intro spreads lines starting at t=0 and ends up several lines ahead of the vocals for the whole song. Irrelevant for lines that already have a real timestamp (Whisper or manual anchors already skip the intro correctly on their own). |
| `--no-next-line` / `--no-meta` | Hide the dim next-line preview / title+artist overlay |
| `--keep-work` | Keep the generated `.ass` + background PNG next to `--out` for inspection |

**Background videos re-encode slower than image/gradient backgrounds**
(ffmpeg has to decode the loop every frame instead of holding one still
frame) — for a long song this can take a while; don't be surprised if it
runs well past a minute, and consider running it with a longer timeout or in
the background rather than assuming it hung.

> Nền từ **frame video YouTube** (thay gradient): trích frame từ video tài
> liệu/tin tức liên quan chủ đề → crop bỏ logo/ticker broadcast (crop
> `iw*0.60:ih*0.60` = sạch; 0.72 vẫn còn logo!) → Ken Burns zoom+pan xen kẽ →
> xfade crossfade 0.5s → burn ASS. Chi tiết + script: `references/video-frame-background.md`.

## After rendering

1. Spot-check the result before calling it done — pull 2-3 frames at
   different points in the song and look at them (don't just trust the exit
   code):
   ```bash
   ffmpeg -y -ss <seconds> -i out.mp4 -frames:v 1 frame.png
   ```
   Confirm: lyrics are legible and correctly synced-looking, no leftover
   `{...}` tag text baked into the picture (means a text-escaping bug), no
   `□`/tofu boxes (means the font lacks glyphs for the script — try
   `--font "Noto Sans"` or another Unicode-broad font).
2. Deliver the MP4 to the user (send the file / tell them the path).
3. If the JSON summary showed `lines_with_manual_time` well below the total
   line count, mention that the timing was auto-paced and offer the LRC
   route (below) if they want tighter sync.

## Getting real per-line timing

Plain even-spacing auto-pacing is a reasonable default but is *not*
beat-accurate. There are three ways to get real per-line timestamps, in
order of how often you'll reach for them:

### 1. Auto-align with Whisper (fastest path when you only have raw audio + text)

> Tiếng Việt hát: transcript Whisper sai ~64% nhưng timing dùng được. Workflow ghép timestamp + lời gốc (và pitfall offset làm cụt đuôi video): xem `references/vietnamese-singing-timing.md`.

`scripts/align_lyrics.py` transcribes the audio with
[OpenAI Whisper](https://github.com/openai/whisper)'s word-level timestamps,
then **fuzzy-matches** that transcription against the user's own lyric
lines — it never burns Whisper's transcript into the video, only uses it to
find *when* each of the user's real lines starts. This makes it robust to
the kind of noise real transcription has (misheard words, dropped/added
filler, punctuation differences): a line only needs a couple of its words to
land a confident match to get a good start time.

```bash
python3 .claude/skills/karaoke-video/scripts/align_lyrics.py \
  --audio song.mp3 --lyrics lyrics.txt --language vi \
  --out synced.lrc
# then:
python3 .claude/skills/karaoke-video/scripts/karaoke_video.py \
  --audio song.mp3 --lyrics synced.lrc --out karaoke_out.mp4
```

Needs `pip install openai-whisper` (pulls in `torch`) and, the first time a
given `--model` size is used, an internet-connected download of that model
checkpoint (tens of MB for `tiny`/`base`, ~1.5GB for `large-v3`) — this only
needs to happen once, it's cached after. **Always pass `--language`** for
non-English lyrics; Whisper's auto-detection is unreliable on short or sung
audio and a wrong guess wrecks alignment quality. `small` is a reasonable
default; step up to `medium`/`large-v3` for tougher audio if accuracy
matters more than speed (CPU transcription gets noticeably slower at each
step up).

The script prints how many lines it could confidently place
(`lines_matched` vs `lines_unmatched` in its JSON summary). Lines it
couldn't place are left untimed in the `.lrc` on purpose —
`karaoke_video.py`'s `effective_times()` interpolates those automatically
between whatever real anchors exist, so a partial alignment still produces a
fully-timed video instead of an error. If a lot of lines come back
unmatched, that's a signal to try a bigger `--model` or double-check
`--language`, not something to silently ignore.

**Sanity-check the result** the same way you'd check the final video — spot
read a few `[mm:ss.xx]` timestamps in the output `.lrc` against where you'd
expect those lines to fall in the song before rendering, especially for the
first run on a given song.

### 2. Use an existing synced `.lrc`

From this app, another karaoke tool, or a lyrics site — just pass it via
`--lyrics` on `karaoke_video.py` directly, no alignment step needed.

### 3. Manual sync in the web app

Point the user at the Karaoke Studio web app in this repo (open
`index.html`, paste lyrics, load the audio, use the "Đồng bộ" tab to tap
through each line in time, then "Xuất .lrc") and re-run this skill on the
exported file once they're done. Best when Whisper alignment leaves too many
lines unmatched (e.g. heavily auto-tuned vocals, non-lexical ad-libs) or the
user wants frame-perfect control.

> Skill package không kèm sẵn `index.html` — nếu user cần web app offline
> để tự căn timing, dùng `templates/karaoke-studio-offline.html` (1 file,
> mở trực tiếp trong trình duyệt, không cần server; Space = play/pause,
> click dòng = đặt timestamp, Enter = dòng tiếp theo, nút Xuất/Tải .lrc).

Don't try to guess line timing from lyrics content alone (no audio analysis
at all) unless every option above is unavailable — say plainly that it'll
be even-spacing, not real sync, if you fall back to that.

## Why ASS karaoke tags (not frame-by-frame drawing)
The web app draws the wipe effect on a `<canvas>`, frame by frame, in
JavaScript. Reimplementing that pixel-by-pixel in Python/ffmpeg would be
slow and fragile. Instead this skill builds an **ASS subtitle file**
(`.ass`) using the format's native karaoke tag, `\kf`, which is the same
mechanism dedicated karaoke/anime-fansub tools use: each line is split into
per-character segments, each tagged with how many centiseconds it takes to
"fill", and `ffmpeg`'s `ass` video filter (backed by `libass`) renders the
color wipe efficiently as it burns the subtitle onto the video. One `ffmpeg`
pass then does background scaling/cropping, subtitle burn-in, and audio mux
together — no per-frame Python image generation needed. See
`references/ass_format.md` if you need to hand-edit or debug the generated
`.ass` file.

## Known limitations (tell the user if relevant, don't silently paper over)

- **A lone `[00:00.00]` line in an imported `.lrc` is ambiguous** — it could
  be a real "starts at the first second" cue or an unsynced placeholder from
  the web app's export. The parser treats it as real unless there are
  *multiple* identical `[00:00.00]` lines in the file (then all but the
  first are treated as unsynced), matching the app's own export behavior.
  This is an inherent limitation of the LRC format, not something fixable
  by cleverer parsing.
- Auto-paced lines are **evenly spaced**, not beat-matched — fine for a
  rough draft, not for anything that needs to look professionally tight.
- Very long, unbroken lines will auto-wrap (ASS `WrapStyle 0`, same idea as
  the web app), but extremely long single "words" (no spaces) can still
  overflow the frame width — ask the user to add a line break if that
  happens.
