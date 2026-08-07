"""Step 3 — render the whole narration as ONE continuous audio file.

Per-segment TTS is the classic mistake: every clip restarts the speaker's
breath and the pacing drifts. Instead the script is chunked only when it must
be, and each chunk is given the neighbouring text so the model keeps its
prosody across the seam.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from .common import Project, die, info, media_duration, need_binary, run, step

BASE = "https://api.elevenlabs.io/v1/text-to-speech"


def _chunks(segments: list[dict], limit: int) -> list[list[dict]]:
    out, buf, n = [], [], 0
    for seg in segments:
        L = len(seg["text"]) + 1
        if buf and n + L > limit:
            out.append(buf)
            buf, n = [], 0
        buf.append(seg)
        n += L
    if buf:
        out.append(buf)
    return out


def _tts(text: str, prev: str, nxt: str, out: Path, cfg: dict) -> None:
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        die("ELEVENLABS_API_KEY is not set.")
    payload = {
        "text": text,
        "model_id": cfg["model_id"],
        "voice_settings": {
            "stability": cfg["stability"],
            "similarity_boost": cfg["similarity_boost"],
            "style": cfg.get("style", 0.0),
            "speed": cfg.get("speed", 1.0),
            "use_speaker_boost": True,
        },
    }
    if prev:
        payload["previous_text"] = prev[-600:]
    if nxt:
        payload["next_text"] = nxt[:600]

    url = f'{BASE}/{cfg["voice_id"]}?output_format=mp3_44100_128'
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={"xi-api-key": key, "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        die(f"ElevenLabs {e.code}: {e.read().decode()[:400]}")


def build(project: Project, force: bool = False) -> dict:
    step("STEP 3 — render voiceover")
    m = project.load()
    project.ensure_dirs()

    if project.voice.exists() and not force:
        info(f"voice.wav already exists ({media_duration(project.voice):.1f}s)"
             " — use --force to redo")
        return m

    vcfg = project.cfg["voice"]
    if vcfg["voice_id"].startswith("PUT_YOUR"):
        die("Set voice.voice_id in config.json first.")

    need_binary("ffmpeg")
    parts = _chunks(m["segments"], vcfg["max_chars_per_request"])
    info(f"{len(parts)} TTS request(s)")

    files: list[Path] = []
    for i, group in enumerate(parts):
        text = " ".join(s["text"] for s in group)
        prev = " ".join(s["text"] for s in parts[i - 1]) if i else ""
        nxt = " ".join(s["text"] for s in parts[i + 1]) if i + 1 < len(parts) else ""
        dst = project.audio_dir / f"part_{i:02d}.mp3"
        if not dst.exists() or force:
            _tts(text, prev, nxt, dst, vcfg)
        info(f"part {i + 1}/{len(parts)}")
        files.append(dst)

    listing = project.audio_dir / "parts.txt"
    listing.write_text(
        "".join(f"file '{p.name}'\n" for p in files), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
         "-i", str(listing), "-ar", "44100", "-ac", "1",
         str(project.voice)])

    dur = media_duration(project.voice)
    m["stats"]["voice_seconds"] = round(dur, 2)
    project.save(m)
    info(f"voice.wav → {dur / 60:.2f} min")
    return m
