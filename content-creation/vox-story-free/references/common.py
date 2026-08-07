"""Shared helpers: paths, config, manifest I/O, text normalisation."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------
# config + project layout
# --------------------------------------------------------------------------
def load_config(path: str | None = None) -> dict:
    p = Path(path) if path else ROOT / "config.json"
    if not p.exists():
        die(f"Config not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


class Project:
    """All paths for one video project live here."""

    def __init__(self, cfg: dict, slug: str | None = None):
        self.cfg = cfg
        self.slug = slug or cfg["project"]["slug"]
        self.dir = ROOT / "projects" / self.slug
        self.script = self.dir / "script.txt"
        self.manifest = self.dir / "manifest.json"
        self.audio_dir = self.dir / "audio"
        self.voice = self.audio_dir / "voice.wav"
        self.images_dir = self.dir / "images"
        self.clips_dir = self.dir / "clips"
        self.out_dir = self.dir / "out"
        self.srt = self.out_dir / "subs.srt"
        self.final = self.out_dir / "final.mp4"

    def ensure_dirs(self) -> None:
        for d in (self.dir, self.audio_dir, self.images_dir,
                  self.clips_dir, self.out_dir):
            d.mkdir(parents=True, exist_ok=True)

    # manifest ------------------------------------------------------------
    def load(self) -> dict:
        if not self.manifest.exists():
            die(f"No manifest yet: {self.manifest}\nRun `segment` first.")
        return json.loads(self.manifest.read_text(encoding="utf-8"))

    def save(self, data: dict) -> None:
        self.ensure_dirs()
        tmp = self.manifest.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        tmp.replace(self.manifest)


# --------------------------------------------------------------------------
# text
# --------------------------------------------------------------------------
_SENT_END = re.compile(r'(?<=[.!?])["\')\]]*\s+')
_ABBREV = {"mr.", "mrs.", "ms.", "dr.", "st.", "no.", "vs.", "etc.",
           "jr.", "sr.", "e.g.", "i.e.", "b.c.", "a.d."}


def split_sentences(text: str) -> list[str]:
    """Sentence split that tolerates common abbreviations."""
    text = re.sub(r"\s+", " ", text.strip())
    if not text:
        return []
    raw = _SENT_END.split(text)
    out: list[str] = []
    for chunk in raw:
        chunk = chunk.strip()
        if not chunk:
            continue
        if out:
            last = out[-1].split()[-1].lower() if out[-1].split() else ""
            if last in _ABBREV:
                out[-1] = f"{out[-1]} {chunk}"
                continue
        out.append(chunk)
    return out


_TOKEN = re.compile(r"[A-Za-z0-9']+")


def norm_token(word: str) -> str:
    m = _TOKEN.findall(word.lower())
    return "".join(m)


def tokenize(text: str) -> list[str]:
    """Surface tokens, punctuation kept attached."""
    return text.split()


# --------------------------------------------------------------------------
# misc
# --------------------------------------------------------------------------
def die(msg: str) -> None:
    print(f"\n  ERROR  {msg}\n", file=sys.stderr)
    raise SystemExit(1)


def info(msg: str) -> None:
    print(f"  ·  {msg}", flush=True)


def step(msg: str) -> None:
    print(f"\n=== {msg} ===", flush=True)


def need_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        die(f"`{name}` not found on PATH. Install it and retry.")
    return path


def run(cmd: list[str], quiet: bool = True) -> None:
    res = subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL if quiet else None,
        stderr=subprocess.PIPE,
        text=True,
    )
    if res.returncode != 0:
        tail = (res.stderr or "").strip().splitlines()[-15:]
        die("Command failed:\n  " + " ".join(cmd[:6]) + " ...\n" +
            "\n".join(tail))


def media_duration(path: Path) -> float:
    need_binary("ffprobe")
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        die(f"ffprobe failed on {path}")
    return float(res.stdout.strip())


def srt_time(seconds: float) -> str:
    if seconds < 0:
        seconds = 0.0
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
