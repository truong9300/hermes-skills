# Fly-In / Fly-Out Animation (Cairo Engine)

## Pattern

Each scene has a "hero image" (oval cutout) that enters from the right, rests with slight sway, then exits to the left.

## Variables

- `sp` = scene progress 0→1 (normalized within scene's start/end seconds)
- `target_x, target_y` = resting position on canvas
- `sec` = absolute seconds from start of video
- `bi` = scene index (for seed uniqueness)

## Phases

### Phase 1: Fly-In (sp 0 → 0.25)
Image slides in from right edge using ease-out cubic.

```python
fly_t = 1 - (1 - (sp/0.25))**3
ix = target_x + int((1 - fly_t) * 200) + sway_x
iy = target_y + sway_y
```

- `(1-fly_t) * 200`: starts 200px to the right, ends at target_x
- sway_x/sway_y already active (but minimal because sway_factor is small)

### Phase 2: Resting (sp 0.25 → 0.85)
Image stays at target position with gentle sinusoidal sway.

```python
sway_factor = 1  # full sway strength
ix = target_x + int(sway_factor * 8 * sin(sec*0.5+bi))
iy = target_y + int(sway_factor * 8 * cos(sec*0.3+bi))
```

- 8px amplitude at ~2s period (varies per scene)
- Different x/y frequencies for organic feel

### Phase 3: Fly-Out (sp 0.85 → 1.0)
Image slides out to the left using ease-in quadratic.

```python
fly_t = ((sp - 0.85) / 0.15)**2  # ease-in
ix = target_x - int(fly_t * 500) + sway_x
iy = target_y + sway_y * (1 - fly_t*0.5)
```

- `fly_t * 500`: slides 500px left (off-screen)
- sway diminishes smoothly

## Smooth Sway Factor

Prevents jitter at phase transitions:

```python
if sp < 0.25:
    sway_factor = (sp / 0.25) ** 2         # build up smoothly
elif sp > 0.85:
    sway_factor = ((1 - sp) / 0.15) ** 2   # fade out smoothly
else:
    sway_factor = 1                         # full sway
```

Without this, there's a sudden position jump at sp=0.25 and sp=0.85.

## Fade Alpha

```python
if sp < 0.25:      fade_alpha = min(1, sp / 0.12)
elif sp < 0.85:    fade_alpha = 1
else:              fade_alpha = max(0, (1 - sp) / 0.12)
```

In Cairo: `if fade_alpha < 1: ctx.paint_with_alpha(fade_alpha) else: ctx.paint()`
