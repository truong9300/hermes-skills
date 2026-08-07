# Colab Free GPU Video Generation

Use Google Colab's free T4 GPU (12GB VRAM) to generate AI video clips at no cost.

## LTX-Video on Colab

**Best model for T4:** [Lightricks/LTX-Video](https://github.com/Lightricks/LTX-Video) — 10.7K ⭐, optimized for consumer GPUs.

### Notebook (4 clips, auto-download)

1. Open [colab.research.google.com](https://colab.research.google.com)
2. Runtime → Change runtime type → T4 GPU
3. Run these cells:

**Cell 1 — Install:**
```python
!pip install diffusers transformers accelerate torch torchvision --quiet
```

**Cell 2 — Generate:**
```python
import torch, os
from diffusers import DiffusionPipeline
from diffusers.utils import export_to_video

pipe = DiffusionPipeline.from_pretrained(
    'Lightricks/LTX-Video',
    torch_dtype=torch.float16
)
pipe.to('cuda')
pipe.enable_attention_slicing()

prompts = [
    'Mount Fuji at sunset cherry blossoms',
    'Japanese zen garden koi pond',
    'Snow on red torii gate Fushimi Inari',
]

for i, p in enumerate(prompts):
    frames = pipe(p, num_frames=49, height=512, width=768).frames[0]
    export_to_video(frames, f'/content/clip_{i+1}.mp4', fps=8)
```

**Cell 3 — Download:**
```python
!zip -j /content/videos.zip /content/clip_*.mp4
from google.colab import files
files.download('/content/videos.zip')
```

## Important Notes

- **T4 session limit:** ~12h continuous, then disconnects. Save outputs before that.
- **Free tier throttling:** Colab may limit usage if too many sessions. One session/day is fine.
- **Model choice:** LTX-Video works well on T4. Stable Video Diffusion (image→video) is a fallback if LTX fails.
- **Output quality:** 512x768, ~3-5s clips, ~30-60s per clip generation. Enough for short B-roll.
- **Not a replacement for Pexels:** Use for specific clips that stock footage can't cover. Pexels is faster and free-er.
