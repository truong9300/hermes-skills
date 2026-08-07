# Background Music Generation (free, no copyright)

## Method 1: ffmpeg built-in (most reliable)

Generate ambient music using only ffmpeg built-in filters — no downloads, no copyright issues.

```bash
# Get audio duration first
DUR=$(ffprobe -i audio.mp3 -show_entries format=duration -v quiet -of csv=p=0)

# Generate pink noise + lowpass/highpass = ambient drone
ffmpeg -f lavfi -i "anoisesrc=d=${DUR}:c=pink:a=0.5" \
  -af "volume=0.3,lowpass=f=800,highpass=f=100" bg-music.mp3
```

Parameters:
- `c=pink`: pink noise (sounds natural, like wind/water)
- `a=0.5`: source amplitude
- `volume=0.3`: final volume (quiet background)
- `lowpass=f=800`: remove harsh high frequencies
- `highpass=f=100`: remove rumbling low frequencies

## Mixing with voiceover

During final ffmpeg stitch:

```bash
ffmpeg -y -framerate 30 -i frames/frame_%05d.png \
  -i voiceover.mp3 -i bg-music.mp3 \
  -filter_complex "[1:a][2:a]amix=inputs=2:duration=first:weights=1 0.15[audio]" \
  -map 0:v -map "[audio]" -c:v libx264 -c:a aac -shortest output.mp4
```

- `weights=1 0.15`: voiceover at 100%, music at 15%
- Adjust 0.15 up/down based on content type (0.1 for speech-heavy, 0.2 for music-only)

## Advanced: Generative ambient with multiple sine tones

For a more musical drone, layer sine waves:

```bash
ffmpeg -f lavfi -i "sine=f=174:d=${DUR}:vol=0.08" \
  -f lavfi -i "sine=f=285:d=${DUR}:vol=0.05" \
  -f lavfi -i "sine=f=396:d=${DUR}:vol=0.04" \
  -f lavfi -i "anoisesrc=d=${DUR}:c=pink:a=0.02" \
  -filter_complex "amix=inputs=4:duration=first:weights=1 1 1 0.5[out]" \
  -map "[out]" -c:a libmp3lame bg-music.mp3
```

(Frequencies: 174Hz = Solfeggio "healing", 285Hz = calm, 396Hz = grounding)
