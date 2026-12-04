# Meta AI Video

Make a Vietnamese talking-character short film with meta.ai image-to-video
(native Vietnamese dialogue built in) plus a separate VieNeu voice dub, from
script to finished MP4. Proven on two full remakes: a 35-scene 6-minute film
and a 28-scene 4:40 film, both 1280x720 16:9 24fps.

## Pipeline in six stages

1. **Script** — one scene per 10 seconds of film. Each scene: action,
   characters, dialogue rewritten in your own words (never copy source
   subtitles verbatim), a still prompt and a motion prompt. Keep every
   scene's dialogue readable inside 8.9 seconds (about 26 words max).
   Save dialogue separately as `lines.json`: scene, file
   (`narration<scene>_<character>.mp3`), speaker, text.
2. **Reference portraits + stills** — one fixed portrait per character,
   then one still per scene with that portrait as identity reference.
   See `expressive_face_prompts` for face, eye and identity rules.
3. **Animate** — turn each still into a 10-second clip on meta.ai through
   the BrowserMCP bridge to real Chrome on the VPS.
4. **Dub** — clone one voice per character with VieNeu-TTS and synthesize
   every line from `lines.json`.
5. **Stitch** — mix clip audio with the dub, concatenate in scene order.
6. **Verify** — ffprobe, black-frame check, dialogue-above-background
   check, dialogue end time per scene. Fix, then deliver.

Work in this order and checkpoint after every stage. Test a new character
or a new trick on 3 scenes first, show it, then scale up.

## Animate on meta.ai through the bridge

The bridge is `~/workspace/browsermcp-bridge/bridge.py`. It speaks MCP
JSON-RPC over stdio through SSH to the VPS, where `@browsermcp/mcp` 2.5.0
runs under Node 24.23.0 (call Node by full path, it is not on the SSH PATH).
Chrome must run in the interactive RDP session (Session 2); launch it with
a Scheduled Task using LogonType Interactive. The real extension ID is
`bjfgambnhccakkhmkepdoekmckoijdlc` (Browser MCP v2.2.3); the ID in the
project README is a self-build ID that the Web Store rejects. Pairing is
once per machine: keep the server alive with `bridge.py hold 600` while the
user clicks Allow in the extension popup. If a later call reports "Click
Allow...", run `hold 600` and retry — it self-recovers, no user click needed.

Commands:

```text
bridge.py list
bridge.py call browser '{"commands":"..."}' [--timeout N]
bridge.py hold <seconds>
```

The single `browser` tool takes multi-line commands: goto, click, fill,
type, press, wait, tab list/new/select/close, snapshot, find, get
text/value/count/url/title, screenshot, eval, upload, download, help.

Rules that cost hours when broken:

- Every call starts with `tab select <id>`. Snapshot refs are valid ONLY
  inside the call that took them; never reuse a ref in a later call.
- **Type or fill the text FIRST, then upload the image.** Filling the
  meta.ai composer wipes an already attached image.
- The page's Download button produces no file. Get the clip URL with
  `eval video.currentSrc` (an fbcdn link) and download it on the VPS with
  Invoke-WebRequest. Right after "Done", `eval` may return empty because
  the video element is not attached yet — wait 30 seconds and retry.
- Render takes about 2 to 3.5 minutes per scene. Poll for the video element
  instead of guessing.
- Put dialogue in the motion prompt in curly quotes “ ”, never ASCII `"`,
  because ASCII quotes break the bridge's eval command.
- Describe each speaking character's voice in the motion prompt (pitch,
  pace, accent, mood), then its line. This is cheap and never breaks the
  dialogue, but do not rely on it: see the dialogue facts below.
- **Do not write exact second marks into a motion prompt.** Time marks
  ("seconds 1-3 ... seconds 4-7 ...") work only as a rough order, not as
  a clock: verified 2026-12-04, the first line landed 0-3.5s (asked
  1-3s) but the second line landed 7.8-9.3s (asked 4-7s), leaving the
  middle window nearly silent. Beats still happen in the right order,
  with blurry boundaries and about ±2 seconds of drift. To control
  timing, split the action across separate 10-second clips instead of
  stuffing several timed beats into one clip.
- A clip never cuts to another scene: it is one continuous shot from one
  still. Scene changes happen only between clips at the stitch.
- Never use a push-in in a motion prompt. Use steady camera or a slow pan,
  especially for crowd scenes: a push-in crops a character out mid-clip.
  Check the mid-clip frame (t=5s) for every crowd scene and regenerate
  clips with heavy cropping.
- **Never stage adversaries side by side facing the same way.** In a
  confrontation, the two sides must FACE EACH OTHER: dogs on one side of
  the frame looking toward the men, men on the opposite side looking back
  at the dogs, eyes meeting. Never put both sides shoulder to shoulder
  looking off in the same direction, and never let both sides turn their
  backs in the same direction. For a chase-off, the fleeing side runs
  TOWARD the camera looking back, the chasers right behind them facing
  the same way as the camera — never everyone with backs to the camera.
- For blocking-critical scenes (face-offs, crowds), use an absolutely
  steady camera plus "stay in frame for the whole clip". A "slow camera
  pan" can drift off the still's composition and lose a character
  mid-clip. Check frames at t=2, t=5 and t=8, not just the middle.

## Action scenes: the four-beat grammar (verified 2026-12-04)

Adapted from fight-choreo (Wuxin-Film-Skill) and tested on episode 27
scene 18 against the old prompt: the new clip clearly won — the
shoulder-check → fall → dust → guard-stance chain reads on screen, both
dogs stay in frame at t=2/5/8, both dialogue lines land in order. The old
clip was a static close-up of the end state: no fall, no dust, one
dialogue line missing.

- **The still is the setup, not the ending.** For an action scene, the
  still must show the moment just BEFORE the hit: opponents facing each
  other, weight on the back paws, shoulder forward, the other rearing
  up. A still that already shows the end state (loser already down)
  leaves the clip nothing to perform — it stays static for 10 seconds.
- **Write the motion as one four-beat cause-and-effect chain: setup →
  force → reaction → recovery.** Name the anchor paw, which shoulder or
  paw strikes, which way the opponent falls, and the end pose (guard
  stance, loser flat on its back). One clear chain per 10-second clip;
  a complex fight splits across clips.
- **Prove the hit with physical evidence, not light effects:** dust
  kicking up where the loser lands, rolling, skidding, a held recovery
  frame. meta.ai renders dust and rolling better than light beams, and
  dust is checkable by eye at t=5.
- Translate human martial-arts moves into dog anatomy: hands → front
  paws, punch → shoulder check / swipe, low kick → leg sweep / trip.
  Never write "punch" or "kick" for a dog, or meta.ai may draw human arms.
- Shot size follows scene type: action = medium shot (face still large,
  but body and anchor paws visible); dialogue-only = close-up.
- Cost: the setup beat eats about 2 seconds of the clip. If the face-off
  moment itself matters, give it its own clip.

## What meta.ai dialogue really does (verified 2026-12-04)

- meta.ai DOES generate Vietnamese dialogue in the clip, matching the
  requested lines. Verified by transcribing clips with faster-whisper tiny:
  language vi, probability 1.00, dialogue spanning most of the 10 seconds,
  loud and clear.
- It gives different characters clearly different voices on its own
  (measured F0 gap about 96-116 Hz between two speakers). A clip made
  WITHOUT any voice description had the same gap, so the voice description
  in the prompt is NOT proven to be the cause.
- It does NOT follow the described speaking speed: a character described
  as slow spoke faster than the one described as fast.
- There is NO way to define a voice per character on meta.ai web: no voice
  list, no voice ID, no saved voice profile. The only lever is the text
  description in the prompt.
- Output resolution varies between renders (1280x720 one time, 1152x768
  the next). Normalize every clip to 1280x720 with scale and pad when
  stitching.
- Consequence: use meta.ai dialogue for quick drafts, and keep the separate
  VieNeu dub for a finished film that needs one fixed voice per character
  across all scenes.

## Dub with VieNeu-TTS (AIEVv2, offline)

VieNeu-TTS v3 Turbo is offline, free, Vietnamese-first, and clones a voice
from a 3-8 second clean reference. Code and weights are Apache 2.0. Use
only the `v3turbo` mode: the v2 preset pack inside the package is CC BY-NC,
so never switch mode away from v3turbo.

Setup: venv with `pip install vieneu` plus torch CPU and torchaudio.
**Monkeypatch `torchaudio.load` to use soundfile BEFORE importing vieneu**
(torchaudio 2.9+ routes through torchcodec, which fails without FFmpeg
shared libraries). API, as used by the AIEVv2 worker:

```python
from vieneu import Vieneu
v = Vieneu()                       # loads v3turbo
v.list_preset_voices()
v.infer(text, voice=<name>, style=<preset's own style>)  # style must be
                                                          # passed per preset
v.add_voice(name, ref_path, denoise=True, save=False)     # save=False is
                                                          # mandatory
```

- `save=False` is mandatory: `save=True` permanently pollutes the
  package's voices file.
- Cloned voices live only inside the running process: re-register every
  clone at the start of every run.
- Reference audio: 3-8 seconds, clean speech, no music or noise. Pick the
  existing narration closest to 6 seconds; longer is not better.
- `infer()` has NO speed parameter, so fast/slow delivery survives only in
  the text (stretched vowels on stressed words, `!` and `...` for pacing).
  Keep the comedic rewrite in the text, not in a setting.
- Max 256 characters per line. Output is 48 kHz mono.
- Generation runs about 1.7x realtime on a CPU-only VM.
- If a scene's dialogue totals over 8.9 seconds, speed up just that line
  with ffmpeg `atempo` and keep the original file.

Comedy delivery (proven): rewrite lines with stretched vowels on stressed
words only (max 2-3 repeated vowels), `expressive_level: "high"` when using
the 11labs service instead, speed 0.9 for slow lines and 1.1 for fast lines
there; with VieNeu the speed variation cannot be reproduced, so the text
carries the comedy alone.

## Stitch and verify

Mixing (ffmpeg): clip original audio at 0.35, narration placed from 0.3
seconds into each scene, `amix duration=first`, concatenate in scene
order, libx264 crf 20 preset veryfast, aac 160k, faststart.

- **Always use `amix=normalize=0`.** The default `normalize=1` divides
  the level by the number of inputs only while that input is playing, so
  the dubbed dialogue window gets lowered about 9.5 dB while the silent
  tail does not — dialogue ends up buried 0-2 dB above background. With
  `normalize=0` the dialogue stays about 6+ dB above background. Films
  stitched earlier with the default (episode 23 v2, v2-vieneu, episode 27
  trial) likely have quieter dialogue than measured; if dialogue sounds
  buried in those, re-stitch with `normalize=0` — no need to redo clips
  or dubbing.

- **Measure each clip's loudness first.** meta.ai now speaks, so a clip's
  original audio can be very loud and drown the dub in a double voice.
  Scan every clip's audio with faster-whisper first: in practice ALL 28
  clips of a film had native Vietnamese dialogue, so the safe fix is to
  mute the original audio entirely (0) and keep only the VieNeu dub —
  dialogue windows stay normal and the tails go silent (-91 dB). The
  price: the film loses all ambient sound. If a clip has no native
  speech, 0.35 keeps its ambience; never leave a speech clip at 0.2, it
  still leaks through.
- Normalize every clip to 1280x720 (scale + pad) before concatenating,
  because meta.ai returns mixed resolutions.
- Verify the finished film: ffprobe (duration, 1280x720, 24fps, h264+aac),
  blackdetect finds 0 black segments, dialogue ends before 9.2 seconds in
  every scene, dialogue audible above background.
- Never overwrite an earlier version. Each pass gets its own file and
  folder (`v2/`, `v2-vieneu/`, `trial/`).

## Traps

- `/tmp` is wiped when the VM is replaced. Durable work lives under
  `~/workspace/`, never in `/tmp`.
- Large pip downloads (torch) fail on the 512 MB tmpfs: point TMPDIR at
  home. HuggingFace downloads need `NO_PROXY=localhost,127.0.0.1`.
- A copied Chrome profile loses the Facebook login (app-bound encryption),
  so end-to-end submit-and-render cannot be verified headlessly.
- Do not retry Chatterbox for Vietnamese: it has no official Vietnamese
  support, is unmaintained since August 2026, and its model download fails
  from HuggingFace on this machine.
- 11labs alternative: the `11labs.id.vn` service works with Vbee and
  MiniMax voice IDs only; ElevenLabs voice IDs are rejected. The API key
  lives in the user's "Khóa API" sheet; read it with the Sheets CLI and
  never print it in chat, files, logs, or memory.

## Related skills

- `expressive_face_prompts` — face, eye and identity rules for stills.
- `vietnamese_tts_in_live_apps` — Vietnamese voice in live apps.
- `tiktok_live_bridge` — real TikTok LIVE comments and gifts.
