# ffmpeg drawtext Pitfalls (Termux / Android)

Collected issues when using `drawtext` filter on Termux ARM. Most produce exit code 234 or silent failures.

## 0. Slashes in Text (`/`) Cause Filter Parsing Errors

**Problem:** `text=/never-the-less/` containing `/` at start/end makes ffmpeg treat the text as a filter path separator. Combined with `enable=between(t,2,N)`, the `2` in `t,2` is misinterpreted as a filter name: `[AVFilterGraph @ ...] No such filter: '2'`

**Fix 1 — Remove slashes (safest):** Use plain phonetic without delimiters:
```python
# WRONG — "No such filter: '2'" error
drawtext=text=/never-the-less/:...

# RIGHT — works
drawtext=text=never-the-less:...
```

**Fix 2 — Enclose in single quotes** (works in direct CLI, unreliable in Python subprocess):
```bash
drawtext=text='/never-the-less/':...
```

**Fix 3 — In Python subprocess.run() with f-strings:** Use single quotes inside the filter string:
```python
f"drawtext=text='/never-the-less/':fontfile={FONT}:..."
```

**Root cause:** `/` in filter graph has special meaning (path in some contexts). The parser sees `...:/never-the-less/...` and interprets the text as starting a new filter graph segment.

---

## 1. `%` Is a Format Specifier

In ffmpeg drawtext, `%` is a format specifier. A literal `%` must be escaped.

**WRONG** → `Stray %` error:
```
drawtext=text='11.5% Employer Contribution'
```

**RIGHT** (single `\` escape):
```
drawtext=text='11.5\% Employer Contribution'
```

**In Python subprocess.run()** (no shell):
```python
f"drawtext=text='11.5\\% Employer Contribution'"
```

**SAFEST:** write "percent" instead of `%`.

## 2. Spaces in Text Must Be Quoted

**WRONG** — ffmpeg sees `thoai` as an option:
```
drawtext=text=Tuy nhien:fontcolor=white
```

**RIGHT** — single quotes around text with spaces:
```
drawtext=text='Tuy nhien':fontcolor=white
```

## 3. Vietnamese / Unicode Text Needs fontfile

On Termux, default drawtext font does NOT support Vietnamese diacritics (ê, ư, ơ, ấ, ề). Specify DejaVuSans:

```
FONT='/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf'
drawtext=text='Phát triển':fontfile=$FONT:fontcolor=white
```

Without `fontfile`, Vietnamese chars render as boxes or exit code 234.

## 4. `fontcolor=#RRGGBB` — Wrong Syntax

**WRONG** — `#` is not supported:
```
fontcolor=#FFD700
```

**RIGHT** — use `0x` prefix or named colors:
```
fontcolor=0xFFD700
fontcolor=yellow
```

## 5. Enable Expressions Kill Performance on Long Videos

`enable='between(t,START,END)'` evaluates every frame. With 5+ drawtext + enable on a 7-min video at `preset=fast`, speed drops to **0.27x** on ARM.

**Short content (<3 min):** fine.
**Long content (7+ min):** use `preset=ultrafast` AND `crf=30` OR skip drawtext entirely.

## 7. Double vs Single Backslash for `%` Escape

The common `%` escape mistake in Python:

```python
# WRONG — produces \\% which ffmpeg sees as \ + stray %
text = '11.5\\\\% Employer Contribution'

# RIGHT — single backslash + % in the string
text = '11.5\\% Employer Contribution'
```

In ffmpeg's filter string, `\%` is a literal percent. In Python source, that's `'\\%'` (backslash + percent). If you use `'\\\\%'`, ffmpeg sees `\\%` → strips the first backslash → `%` remains special → "Stray %" error.

## 8. Double-Nested List in subprocess.run()

Misplaced brackets cause `TypeError: expected str, bytes or os.PathLike object, not list`:

```python
# WRONG
cmd = [
    ['ffmpeg', '-y', '-i', 'input.mp4', ...]  # outer [] AND inner [] 
]

# RIGHT
cmd = ['ffmpeg', '-y', '-i', 'input.mp4', ...]  # flat list
subprocess.run(cmd, check=True)
```

## 9. Python subprocess Shadowing Local Import

If you `import subprocess, json` inside a function where `subprocess` was already imported at the top level, Python raises `UnboundLocalError: cannot access local variable 'subprocess'` at the earlier `subprocess.check_output()` call. Keep imports at module level.

```python
# WRONG
import subprocess  # top level
async def main():
    import subprocess, json  # shadows! UnboundLocalError on earlier subprocess calls

# RIGHT — only top-level imports
import subprocess, json, os, ...
async def main():
    # use subprocess freely
```

## 10. `shortest` + `c:v copy` Truncation

When mixing video (copy) + audio (encode):
```bash
ffmpeg -i video.mp4 -i audio.ogg -c:v copy -c:a aac -shortest out.mp4
```

With `-c:v copy`, the video stream keeps its original GOP structure and `-shortest` can only cut at keyframes. This clips 0.5-3s off the end. **Fix:** Use explicit `-t <seconds>` instead of `-shortest`.

## 11. PixVerse/FAL Clips Have NO Audio Stream

When using PixVerse or LTX generated clips (from `video_generate` tool via FAL gateway), the output is **video-only** — no audio stream at all. Trying to mux with `-shortest` produces:

```
Conversion failed!
one of its streams received no packets.
frame=    0 fps=0.0 q=0.0 Lsize=       0KiB
```

**Fix 1 (best):** Use explicit `-t <seconds>` instead of `-shortest`:
```bash
ffmpeg -stream_loop 3 -i bg.mp4 -i voice.ogg \
  -c:v libx264 -c:a aac -t 12 out.mp4
```

**Fix 2:** Add a silent audio track via `anullsrc` so `-shortest` has a reference:
```bash
ffmpeg -stream_loop 3 -i bg.mp4 -f lavfi -i anullsrc=r=44100:cl=stereo \
  -i voice.ogg -map 0:v -map 2:a -c:v libx264 -c:a aac -shortest out.mp4
```

## 12. Shorts TTS Length: Estimating Duration

For YouTube Shorts (60s target), edge-tts at `rate='-5%'` produces roughly:
- 70 chars → ~8-10 seconds
- 150 chars → ~20 seconds  
- 300 chars → ~35-40 seconds
- 500+ chars → ~60 seconds

To fill a 60-second short, write **8-12 spoken lines** (~60 words, 300-500 chars). Template:
1. Word intro (5s)
2. Pronunciation (5s)
3. Meaning in target language (5s)
4. Example sentence (10s)
5. Detailed explanation (15s)
6. Tip (10s)
7. Practice sentence (10s)
