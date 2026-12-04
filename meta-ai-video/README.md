# Meta AI Video skill

Make a Vietnamese talking-character short film with meta.ai image-to-video
(native Vietnamese dialogue built in) plus a separate VieNeu voice dub,
from script to finished MP4.

Read [SKILL.md](SKILL.md). It documents the six-stage pipeline (script →
reference portraits and stills → animate via the BrowserMCP bridge → VieNeu
dub → stitch → verify), what meta.ai dialogue really does and does not do
(verified 2026-12-04), and the traps that cost hours when broken
(fill-before-upload, curly quotes for dialogue, no push-in, loudness-based
mixing, `/tmp` wiped on VM replacement).

Proven on two full remakes: a 35-scene 6-minute film and a 28-scene 4:40
film, both 1280×720 16:9 24fps.

Companion skills: `expressive_face_prompts` (faces, eyes, identity),
`vietnamese_tts_in_live_apps` (Vietnamese voice), `tiktok_live_bridge`
(real TikTok LIVE).
