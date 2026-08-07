# Cairo Female MC Drawing — Code Reference

```python
import cairocffi as cairo

def draw_female_mc(ctx, x, y, scale=1.0):
    """Draw a female MC silhouette at position (x,y) in navy blazer style"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    # Body - professional navy blazer
    ctx.set_source_rgb(0.15, 0.18, 0.35)
    ctx.move_to(-30, 10)
    ctx.line_to(-25, 80)
    ctx.line_to(25, 80)
    ctx.line_to(30, 10)
    ctx.close_path()
    ctx.fill()
    # Collar - white shirt
    ctx.set_source_rgb(1, 1, 1)
    ctx.move_to(-8, 10)
    ctx.line_to(-5, 25)
    ctx.line_to(5, 25)
    ctx.line_to(8, 10)
    ctx.close_path()
    ctx.fill()
    # Head with dark hair
    ctx.set_source_rgb(0.1, 0.1, 0.15)
    ctx.arc(0, -10, 22, 0, 2*math.pi)
    ctx.fill()
    # Hair - shoulder length
    ctx.set_source_rgb(0.08, 0.08, 0.12)
    ctx.arc(0, -10, 20, 0.1, math.pi-0.1)
    ctx.fill()
    # Gold earring accent
    ctx.set_source_rgb(0.78, 0.60, 0.20)
    ctx.arc(-18, 5, 2, 0, 2*math.pi)
    ctx.fill()
    ctx.restore()

# Helper: gradient background
def gradient_bg(ctx, W, H, c1, c2):
    pat = cairo.LinearGradient(0, 0, W, H)
    pat.add_color_stop_rgb(0, *c1)
    pat.add_color_stop_rgb(1, *c2)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

# Helper: gold text
def gold_text(ctx, text, x, y, size=22):
    ctx.set_source_rgb(0.78, 0.60, 0.20)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ctx.move_to(x, y)
    ctx.show_text(text)

# Helper: white text
def white_text(ctx, text, x, y, size=18):
    ctx.set_source_rgb(1, 1, 1)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.move_to(x, y)
    ctx.show_text(text)

# Scene setup
W, H = 640, 360
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(s)
gradient_bg(ctx, W, H, (0.08, 0.12, 0.25), (0.15, 0.20, 0.35))
draw_female_mc(ctx, W//2, H//2 + 20, 1.5)
gold_text(ctx, "3 TƯ DUY LÀM GIÀU", 140, 40, 30)
s.write_to_png("scene.png")
```
