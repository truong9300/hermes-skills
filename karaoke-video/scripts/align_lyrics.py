#!/usr/bin/env python3
"""
Auto-time lyric lines against an audio file using OpenAI Whisper's
word-level timestamps (https://github.com/openai/whisper), then fuzzy-match
the transcription against the user's own lyric text.

Why fuzzy-match instead of trusting Whisper's transcript directly: Whisper
will mishear words, drop/add filler sounds, and get punctuation/diacritics
slightly wrong -- especially on singing rather than speech, and on lower-
resource languages. Rather than burning Whisper's imperfect transcription
into the video, this script only uses Whisper for *timing* and keeps the
user's original, correct lyric text; each line's start time comes from the
first lyric word that can be confidently matched to a transcribed word.

Lines Whisper couldn't confidently place are left untimed in the output
.lrc. That's intentional, not a failure: karaoke_video.py's effective_times()
already knows how to interpolate/auto-pace untimed lines between whatever
real anchors exist (same logic as the Karaoke Studio web app), so a partial
alignment still produces a fully-timed, reasonably-synced video instead of
an error.

See ../SKILL.md for the full usage guide.
"""
import argparse
import difflib
import re
import sys
import unicodedata
from pathlib import Path

# Match the Vietnamese-aware "keep letters (incl. combining diacritics),
# drop everything else" approach -- \w alone strips accented letters in some
# locales, so we explicitly keep the Latin Extended / combining-mark ranges
# lyrics actually use.
_WORD_CHARS_RE = re.compile(r"[^\wÀ-ỹ]+", re.UNICODE)


def normalize_word(w: str) -> str:
    w = unicodedata.normalize("NFC", w).lower()
    w = _WORD_CHARS_RE.sub("", w)
    return w.strip()


def ass_lrc_timestamp(t: float) -> str:
    t = max(0.0, t)
    m = int(t // 60)
    s = t - m * 60
    return f"{m:02d}:{s:05.2f}"


def transcribe_words(audio_path: Path, model_name: str, language: str):
    """Returns a list of {"word": str, "start": float, "end": float}."""
    import whisper  # imported lazily: heavy (torch) and only needed here

    model = whisper.load_model(model_name)
    result = model.transcribe(
        str(audio_path), language=language, word_timestamps=True, fp16=False
    )
    words = []
    for seg in result["segments"]:
        for w in seg.get("words", []):
            words.append({"word": w["word"], "start": w["start"], "end": w["end"]})
    return words, result.get("text", "")


def align_lines(lines, whisper_words, min_match_ratio=0.34):
    """Fuzzy-align normalized lyric words against normalized Whisper words
    and return [{"text": original_line, "time": float|None}, ...].

    Processes lines in order with a cursor that only ever moves forward
    through the Whisper token stream, matching each line only against
    whatever comes *after* the previous line's match. This is deliberate,
    not just an optimization: lyrics repeat (a chorus sung twice is the
    same text). A single global diff over the whole song can match a
    later repeat's words back onto an earlier occurrence's timestamps
    since both are textually identical -- the result still looks like a
    valid alignment but is silently wrong for every repeated section. A
    forward-only cursor makes that structurally impossible: once a
    chorus's words are consumed, the next line (even if it's the exact
    same chorus repeated) can only match against audio still ahead of it.

    Each line only needs a `min_match_ratio` fraction of its words to land
    a confident match -- real transcription has misheard/dropped/extra
    words, and requiring a perfect match would throw away good lines over
    small ASR noise.
    """
    whisper_tokens = [normalize_word(w["word"]) for w in whisper_words]

    line_time = [None] * len(lines)
    cursor = 0
    for li, line in enumerate(lines):
        toks = [normalize_word(t) for t in line.split() if normalize_word(t)]
        if not toks or cursor >= len(whisper_tokens):
            continue
        window = whisper_tokens[cursor:]
        sm = difflib.SequenceMatcher(None, window, toks, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size > 0]
        if not blocks:
            continue
        matched_count = sum(b.size for b in blocks)
        if matched_count / len(toks) < min_match_ratio:
            continue  # too weak to trust -- leave unanchored, let interpolation fill it in

        first_block, last_block = blocks[0], blocks[-1]
        line_time[li] = whisper_words[cursor + first_block.a]["start"]
        cursor = cursor + last_block.a + last_block.size  # never re-search consumed audio

    matched_lines = sum(1 for t in line_time if t is not None)
    return [{"text": lines[i], "time": line_time[i]} for i in range(len(lines))], matched_lines


def write_lrc(path: Path, aligned, title, artist):
    out = []
    if title:
        out.append(f"[ti:{title}]")
    if artist:
        out.append(f"[ar:{artist}]")
    for l in aligned:
        ts = ass_lrc_timestamp(l["time"]) if l["time"] is not None else "00:00.00"
        out.append(f"[{ts}]{l['text']}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(
        description="Auto-time lyric lines against audio using Whisper, output an .lrc file."
    )
    p.add_argument("--audio", required=True, type=Path)
    p.add_argument("--lyrics", required=True, type=Path, help="Plain .txt, one lyric line per line")
    p.add_argument("--out", required=True, type=Path, help="Output .lrc path")
    p.add_argument("--model", default="small",
                    choices=["tiny", "base", "small", "medium", "large", "large-v3", "turbo"],
                    help="Whisper model size. Bigger = more accurate but much slower on CPU. "
                         "'small' is a reasonable default; use 'medium'/'large-v3' for tougher "
                         "audio (e.g. Vietnamese with instrumentation) if you have the time/GPU.")
    p.add_argument("--language", default=None,
                    help="ISO 639-1 code, e.g. 'vi'. Strongly recommended: Whisper's "
                         "language auto-detection is unreliable on short/sung/noisy audio, "
                         "and a wrong guess wrecks alignment quality.")
    p.add_argument("--title", default=None)
    p.add_argument("--artist", default=None)
    args = p.parse_args()

    if not args.audio.is_file():
        sys.exit(f"Audio file not found: {args.audio}")
    if not args.lyrics.is_file():
        sys.exit(f"Lyrics file not found: {args.lyrics}")

    lines = [t.strip() for t in args.lyrics.read_text(encoding="utf-8").splitlines() if t.strip()]
    if not lines:
        sys.exit(f"No lyric lines found in {args.lyrics}")

    try:
        import whisper  # noqa: F401
    except ImportError:
        sys.exit(
            "openai-whisper is not installed. Install it first:\n"
            "  pip install openai-whisper\n"
            "(pulls in torch; the first run of this script also downloads the chosen "
            "model checkpoint from openaipublic.azureedge.net, so it needs unrestricted "
            "internet access once.)"
        )

    print(f"Transcribing with Whisper ({args.model})... this can take a while on CPU.", file=sys.stderr)
    whisper_words, transcript = transcribe_words(args.audio, args.model, args.language)
    if not whisper_words:
        sys.exit("Whisper returned no words at all -- check the audio actually has audible vocals/speech.")

    aligned, matched_count = align_lines(lines, whisper_words)
    write_lrc(args.out, aligned, args.title, args.artist)

    print(
        f"{{\"output\": \"{args.out}\", \"lines\": {len(lines)}, "
        f"\"lines_matched\": {matched_count}, \"lines_unmatched\": {len(lines) - matched_count}, "
        f"\"whisper_word_count\": {len(whisper_words)}}}"
    )
    if matched_count < len(lines):
        print(
            f"Note: {len(lines) - matched_count} line(s) had no confident match and were left "
            f"unanchored -- karaoke_video.py will auto-pace those between the nearest matched "
            f"lines. If too many lines are unmatched, try --model medium/large or double-check "
            f"--language.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
