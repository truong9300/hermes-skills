"""Step 2 — turn each segment into an English image prompt.

Two passes:
  1. A "style bible" derived from the whole script once — era, palette,
     recurring locations and objects. This is what keeps 50 images looking
     like one video instead of a stock-photo pile.
  2. Batched prompt writing, with the style bible injected every time.

Needs ANTHROPIC_API_KEY in the environment.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

from .common import Project, die, info, step

API_URL = "https://api.anthropic.com/v1/messages"


def _call(model: str, system: str, user: str, max_tokens: int = 4000) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        die("ANTHROPIC_API_KEY is not set.")
    body = json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(
        API_URL, data=body, method="POST",
        headers={
            "content-type": "application/json",
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        die(f"Anthropic API {e.code}: {e.read().decode()[:400]}")
    except urllib.error.URLError as e:
        die(f"Anthropic API unreachable: {e}")
    return "".join(b.get("text", "") for b in data.get("content", [])
                   if b.get("type") == "text")


def _parse_json(text: str):
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    start = min([i for i in (text.find("{"), text.find("[")) if i != -1] or [0])
    try:
        return json.loads(text[start:])
    except json.JSONDecodeError:
        die(f"Model did not return valid JSON:\n{text[:500]}")


# --------------------------------------------------------------------------
def _style_bible(model: str, script: str, suffix: str) -> dict:
    system = (
        "You are an art director for a documentary-style YouTube video told "
        "entirely through still AI images. You answer with JSON only — no "
        "prose, no markdown fences."
    )
    user = f"""Read this narration script and define a visual bible for it.

SCRIPT
{script[:12000]}

The fixed style suffix already appended to every prompt is:
{suffix}

Return JSON with exactly these keys:
{{
  "era": "one line — period and region",
  "palette": "3-5 colours that recur",
  "lighting": "one line describing the dominant light",
  "recurring": [
    {{"name": "...", "description": "a fixed 10-20 word phrase to reuse verbatim in every prompt featuring this entity"}}
  ],
  "avoid": ["things that would break the world of this video"]
}}

`recurring` should hold 3-6 entries: the places, objects and figure types
that appear more than once. Their descriptions must be reusable word-for-word
so the images stay consistent."""
    return _parse_json(_call(model, system, user, max_tokens=2000))


def _batch_prompts(model: str, bible: dict, suffix: str,
                   rules: list[str], batch: list[dict]) -> dict[int, str]:
    system = (
        "You write image-generation prompts for a documentary video. "
        "You answer with a JSON array only — no prose, no markdown fences."
    )
    numbered = "\n\n".join(
        f'[{s["idx"]}] {s["text"]}' for s in batch
    )
    rules_txt = "\n".join(f"- {r}" for r in rules)
    user = f"""VISUAL BIBLE
{json.dumps(bible, ensure_ascii=False, indent=2)}

HARD RULES
{rules_txt}

For each numbered narration segment below, write ONE English image prompt.

Requirements per prompt:
- 30-60 words, comma-separated visual clauses, no sentences, no camera brand names.
- Describe a single frozen moment, not a sequence.
- Restate era, location and light every time — the generator has no memory.
- When an entity from `recurring` appears, copy its description verbatim.
- Do NOT append the style suffix; that is added automatically.
- Illustrate the FEELING of the segment. Never try to render dates, numbers,
  names or any written words.

SEGMENTS
{numbered}

Return: [{{"idx": <int>, "prompt": "<string>"}}, ...] — one entry per segment,
same order."""
    arr = _parse_json(_call(model, system, user, max_tokens=4000))
    return {int(item["idx"]): item["prompt"].strip() for item in arr}


# --------------------------------------------------------------------------
def build(project: Project, force: bool = False) -> dict:
    step("STEP 2 — write image prompts")
    m = project.load()
    pcfg = project.cfg["prompts"]
    model = pcfg["model"]
    suffix = pcfg["style_suffix"]

    if m.get("style_bible") is None or force:
        info("deriving style bible from full script…")
        full = "\n\n".join(s["text"] for s in m["segments"])
        m["style_bible"] = _style_bible(model, full, suffix)
        project.save(m)
        info(f'era: {m["style_bible"].get("era", "?")}')

    todo = [s for s in m["segments"]
            if not s.get("chart") and not s.get("composite")
            and (force or not s.get("prompt"))]
    if not todo:
        info("all prompts already written — nothing to do")
        return m

    size = pcfg["batch_size"]
    for i in range(0, len(todo), size):
        batch = todo[i:i + size]
        got = _batch_prompts(model, m["style_bible"], suffix,
                             pcfg["hard_rules"], batch)
        for seg in batch:
            p = got.get(seg["idx"])
            if not p:
                die(f'Model skipped segment {seg["idx"]}')
            seg["prompt"] = f"{p}, {suffix}"
        project.save(m)
        info(f"prompts {i + len(batch)}/{len(todo)}")

    info("done — review manifest.json before generating images")
    return m
