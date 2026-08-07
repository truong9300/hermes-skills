# Reading/debugging the generated .ass file

Run the main script with `--keep-work` and open `.<output-stem>_work/lyrics.ass`
in a text editor. It's plain text — you can hand-edit it and re-render by
running `ffmpeg` yourself if you want to tweak something the script's flags
don't expose.

## Structure

```
[Script Info]           <- canvas size (PlayResX/Y), wrap style
[V4+ Styles]             <- one line per named style (font, size, colors, outline)
[Events]                 <- one Dialogue line per piece of on-screen text
```

## Styles the script generates

- `Active` — the current lyric line, karaoke-highlighted.
- `Next` — the dim preview of the upcoming line.
- `Meta` / `MetaSub` — title / artist, top-left.

## Reading a Dialogue line

```
Dialogue: 0,0:00:05.00,0:00:08.50,Active,,0,0,0,,{\an5\pos(640,360)}{\kf40}N{\kf40}ơ{\kf40}i...
```

- `0:00:05.00` / `0:00:08.50` — start/end timestamps (`h:mm:ss.cs`).
- `Active` — which `[V4+ Styles]` entry to use for color/font/outline.
- `{\an5\pos(640,360)}` — override tags: `\an5` = center-anchored text,
  `\pos(x,y)` = exact pixel position (this is how the script places the
  active line vs. the dimmer next-line preview at different Y coordinates
  instead of relying on style margins).
- `{\kf40}N{\kf40}ơ...` — the karaoke wipe: each character gets its own
  `\kf<centiseconds>` tag saying how long the wipe takes to reach and pass
  it. `PrimaryColour` in the `Active` style paints the *already-wiped*
  (sung) portion, `SecondaryColour` paints the *not-yet-wiped* portion — if
  the highlight/base colors ever look swapped after a manual edit, that's
  the pair to check.

## Color format

ASS colors are `&HAABBGGRR` — alpha first, then blue-green-red (reverse of
the usual `#RRGGBB` you'd type in CSS/HTML). `hex_to_ass_color()` in
`karaoke_video.py` does this conversion; alpha `00` = fully opaque, `FF` =
fully transparent (used for `SecondaryColour`/`OutlineColour` slots that
don't matter for a given style, and for the semi-transparent artist line).

## Common edits

- **Make the wipe less granular** (fewer, chunkier highlight steps instead
  of a smooth per-character sweep): change `karaoke_wipe_text()` to split on
  whitespace (`text.split(" ")`) instead of `list(text)`.
- **Different vertical layout**: adjust the `cy` / `cy_next` computation in
  `build_ass()` — everything is placed via explicit `\pos()`, not style
  margins, so moving one line doesn't cascade into the others.
