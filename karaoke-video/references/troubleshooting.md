# Troubleshooting

## `ffmpeg: command not found`

Install it: `apt-get update && apt-get install -y ffmpeg`. On some minimal
Debian/Ubuntu images the first install attempt 404s on a couple of optional
hardware-video-acceleration packages (`libva2`, `mesa-va-drivers`, etc.) from
a stale package index — if that happens, `apt-get update` (refreshes the
index to the currently-mirrored versions) then retry `apt-get install -y
ffmpeg`, and if dpkg is left in a half-configured state, `apt --fix-broken
install -y` finishes the job. None of those optional packages are needed for
this skill — only the core `ffmpeg` binary with `libx264`/`libass`/`aac`.

## `ffmpeg failed` with an `ass` / `libass` related error in the log

- Check the `.ass` path doesn't contain characters that broke the filter
  string escaping (the script escapes `:` and `\` for the `ass=` filter
  argument, but a truly exotic path — e.g. containing a single quote — can
  still trip it up). Simplest fix: re-run with `--out` pointing at a path
  under a plain directory (no spaces/quotes), or move the audio/lyrics
  there too.
- Confirm libass is actually compiled in: `ffmpeg -filters | grep ass`
  should list an `ass` filter. If it's missing, the installed `ffmpeg`
  build lacks it — reinstall from a distro package (Ubuntu's default
  `ffmpeg` package includes it) rather than a minimal static build.

## Lyrics show as boxes / `□□□` instead of the actual characters

The chosen font doesn't have glyphs for the script in use (common for CJK,
Vietnamese-with-rare-diacritics, Arabic, etc. on a minimal font set). Check
what's actually installed:

```bash
fc-list | grep -i noto   # Noto families have the broadest Unicode coverage
```

Then pass `--font "Noto Sans"` (or whichever broad-coverage family is
present). If nothing suitable is installed, install one:
`apt-get install -y fonts-noto-core` (or `fonts-noto-cjk` for
Chinese/Japanese/Korean lyrics specifically).

## Literal `{\kf40}`-looking text baked into the video

This means lyric text itself contained a literal `{` or `}` that slipped
past `ass_escape()`, or the escaping function was bypassed by a hand edit.
`ass_escape()` in `karaoke_video.py` strips backslashes and swaps braces for
parentheses — if you've modified the script, make sure every place that
writes raw lyric text into a Dialogue line still routes through it.

## Video and audio drift out of sync

This pipeline muxes the original audio track byte-for-byte (`-c:a aac`
re-encodes but doesn't retime it) against a video stream generated at a
fixed `--fps`, so drift shouldn't occur from the render itself. If it does:

- Check the *source* audio file's own duration reported by `ffprobe` matches
  what you expect — a corrupt/truncated audio file will still "work" but
  desync.
- If lyrics are early/late by a roughly constant amount throughout, that's
  what `--offset` is for (matches the web app's "bù giờ" slider) — not a
  sync bug, just untuned timing.

## Background video render is very slow / looks like it hung

Expected for `--bg-video`: ffmpeg has to decode every loop of the source
video (not just hold one still frame like image/gradient backgrounds do),
so a several-minute song can take a while to encode. Let it run — check with
`ffmpeg -y ... 2>&1 | tail` on the log file in the (`--keep-work`) work
directory rather than assuming it's stuck. If it's genuinely too slow,
lowering `--resolution` or raising `--crf` (worse quality, faster encode)
helps more than anything else.
