"""Step 5 — generate every image in parallel.

Resumable: an image already on disk is skipped, so a failed run costs you only
the images that failed. Delete a single file and rerun to regenerate just it.

Providers: fal (Flux), replicate (Flux), vertex (Imagen).
"""
from __future__ import annotations

import base64
import concurrent.futures as cf
import json
import os
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from .common import Project, die, info, step

ASPECT = "16:9"


def _post(url: str, payload: dict, headers: dict, timeout: int) -> dict:
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={"content-type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def _download(url: str, dst: Path, timeout: int) -> None:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        dst.write_bytes(r.read())


# --------------------------------------------------------------------------
def _gen_fal(prompt: str, seed: int, dst: Path, cfg: dict) -> None:
    key = os.environ.get("FAL_KEY") or die("FAL_KEY is not set.")
    data = _post(
        f'https://fal.run/{cfg["fal_model"]}',
        {"prompt": prompt, "image_size": "landscape_16_9", "num_images": 1,
         "seed": seed, "num_inference_steps": cfg["steps"],
         "enable_safety_checker": True},
        {"Authorization": f"Key {key}"},
        cfg["timeout_seconds"])
    _download(data["images"][0]["url"], dst, cfg["timeout_seconds"])


def _gen_replicate(prompt: str, seed: int, dst: Path, cfg: dict) -> None:
    key = os.environ.get("REPLICATE_API_TOKEN") or die(
        "REPLICATE_API_TOKEN is not set.")
    data = _post(
        f'https://api.replicate.com/v1/models/{cfg["replicate_model"]}/predictions',
        {"input": {"prompt": prompt, "aspect_ratio": ASPECT, "seed": seed,
                   "num_outputs": 1, "output_format": "png"}},
        {"Authorization": f"Bearer {key}", "Prefer": "wait"},
        cfg["timeout_seconds"])
    out = data.get("output")
    if not out:
        raise RuntimeError(f'replicate: {data.get("error") or data.get("status")}')
    _download(out[0] if isinstance(out, list) else out, dst,
              cfg["timeout_seconds"])


def _gen_vertex(prompt: str, seed: int, dst: Path, cfg: dict) -> None:
    proj = cfg["vertex_project"] or die("Set images.vertex_project.")
    loc = cfg["vertex_location"]
    token = os.environ.get("GCP_ACCESS_TOKEN") or subprocess.run(
        ["gcloud", "auth", "print-access-token"],
        capture_output=True, text=True).stdout.strip()
    if not token:
        die("No GCP token — run `gcloud auth login` or set GCP_ACCESS_TOKEN.")
    url = (f"https://{loc}-aiplatform.googleapis.com/v1/projects/{proj}"
           f'/locations/{loc}/publishers/google/models/{cfg["vertex_model"]}:predict')
    data = _post(
        url,
        {"instances": [{"prompt": prompt}],
         "parameters": {"sampleCount": 1, "aspectRatio": ASPECT,
                        "seed": seed, "addWatermark": False}},
        {"Authorization": f"Bearer {token}"},
        cfg["timeout_seconds"])
    preds = data.get("predictions") or []
    if not preds:
        raise RuntimeError("vertex returned nothing (often a safety block)")
    dst.write_bytes(base64.b64decode(preds[0]["bytesBase64Encoded"]))


PROVIDERS = {"fal": _gen_fal, "replicate": _gen_replicate,
             "vertex": _gen_vertex}


# --------------------------------------------------------------------------
def _one(seg: dict, project: Project, cfg: dict) -> tuple[int, str | None]:
    dst = project.images_dir / f'img_{seg["idx"]:04d}.png'
    if dst.exists() and dst.stat().st_size > 1024:
        return seg["idx"], None
    fn = PROVIDERS[cfg["provider"]]
    last = ""
    for attempt in range(1, cfg["retries"] + 1):
        try:
            fn(seg["prompt"], seg["seed"], dst, cfg)
            return seg["idx"], None
        except (urllib.error.HTTPError, urllib.error.URLError,
                RuntimeError, KeyError, TimeoutError) as e:
            last = str(e)[:200]
            if dst.exists():
                dst.unlink()
            time.sleep(2 * attempt)
    return seg["idx"], last


def build(project: Project, only: list[int] | None = None) -> dict:
    step("STEP 5 — generate images")
    m = project.load()
    project.ensure_dirs()
    cfg = project.cfg["images"]
    if cfg["provider"] not in PROVIDERS:
        die(f'Unknown provider: {cfg["provider"]}')

    # Check credentials on the main thread: a SystemExit raised inside a
    # worker would be swallowed and look like a generic failure.
    required = {"fal": "FAL_KEY", "replicate": "REPLICATE_API_TOKEN"}
    env = required.get(cfg["provider"])
    if env and not os.environ.get(env):
        die(f"{env} is not set.")
    if cfg["provider"] == "vertex" and not cfg["vertex_project"]:
        die("Set images.vertex_project in config.json.")

    drawable = [s for s in m["segments"]
                if not s.get("chart") and not s.get("composite")]
    segs = [s for s in drawable if s.get("prompt")]
    if len(segs) != len(drawable):
        die("Some segments have no prompt — run `prompts` first.")
    n_charts = len(m["segments"]) - len(drawable)
    if n_charts:
        info(f"{n_charts} chart shot(s) skipped — they are drawn, not generated")
    if only:
        segs = [s for s in segs if s["idx"] in set(only)]

    info(f'{len(segs)} images · provider={cfg["provider"]} '
         f'· {cfg["concurrency"]} in parallel')

    failures: list[tuple[int, str]] = []
    done = 0
    with cf.ThreadPoolExecutor(max_workers=cfg["concurrency"]) as pool:
        futs = {pool.submit(_one, s, project, cfg): s for s in segs}
        for fut in cf.as_completed(futs):
            idx, err = fut.result()
            done += 1
            if err:
                failures.append((idx, err))
            if done % 5 == 0 or done == len(segs):
                info(f"{done}/{len(segs)}")

    for seg in m["segments"]:
        if seg.get("chart") or seg.get("composite"):
            continue
        p = project.images_dir / f'img_{seg["idx"]:04d}.png'
        seg["image"] = p.name if p.exists() else None
    project.save(m)

    missing = [s["idx"] for s in m["segments"]
               if not s.get("chart") and not s.get("composite")
               and not s["image"]]
    if failures:
        info(f"{len(failures)} failed:")
        for idx, err in failures[:8]:
            info(f"  #{idx}: {err}")
    if missing:
        info(f"missing images for segments: {missing}")
        info("rerun `images` to retry only these")
    else:
        info("all images present")
    return m
