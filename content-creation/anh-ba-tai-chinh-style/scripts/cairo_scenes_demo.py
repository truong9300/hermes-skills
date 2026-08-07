#!/usr/bin/env python3.11
"""
Cairo vector illustrations cho style Anh Ba Tài Chính.
Gồm Female MC + scene chuyên nghiệp. Dùng: pip3.11 install cairocffi

Output: images/scene_XX.png (640x360)
"""
import cairocffi as cairo, math, os

W, H = 640, 360
OUT = "images"

def gradient(ctx, c1, c2):
    pat = cairo.LinearGradient(0, 0, W, H)
    pat.add_color_stop_rgb(0, *c1)
    pat.add_color_stop_rgb(1, *c2)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

def draw_mc(ctx, x, y, scale=1.0):
    """Female MC in navy blazer"""
    ctx.save()
    ctx.translate(x, y); ctx.scale(scale, scale)
    ctx.set_source_rgb(0.15, 0.18, 0.35)
    ctx.move_to(-30,10); ctx.line_to(-25,80)
    ctx.line_to(25,80); ctx.line_to(30,10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(1,1,1)
    ctx.move_to(-8,10); ctx.line_to(-5,25)
    ctx.line_to(5,25); ctx.line_to(8,10); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0.1,0.1,0.15)
    ctx.arc(0,-10,22,0,2*math.pi); ctx.fill()
    ctx.set_source_rgb(0.78,0.60,0.20)
    ctx.arc(-18,5,2,0,2*math.pi); ctx.fill()
    ctx.restore()

def gold(ctx, text, x, y, s=22):
    ctx.set_source_rgb(0.78,0.60,0.20)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(s); ctx.move_to(x,y); ctx.show_text(text)

def white(ctx, text, x, y, s=16):
    ctx.set_source_rgb(1,1,1)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(s); ctx.move_to(x,y); ctx.show_text(text)

def scene_01():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.08,0.12,0.25), (0.15,0.20,0.35))
    ctx.arc(320,180,110,0,2*math.pi); ctx.set_source_rgba(0.78,0.60,0.20,0.12); ctx.fill()
    draw_mc(ctx, 320, 200, 1.5)
    gold(ctx, "3 TƯ DUY LÀM GIÀU", 140, 40, 30)
    white(ctx, "Người giàu âm thầm áp dụng", 170, 70, 16)
    s.write_to_png(f"{OUT}/scene_01.png")

def scene_02():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.15,0.10,0.10), (0.25,0.15,0.15))
    draw_mc(ctx, 120, 210, 1.2)
    for i in range(6):
        ctx.arc(400,250-i*18,22,0,2*math.pi); ctx.set_source_rgb(0.78,0.60,0.20); ctx.fill()
    gold(ctx, "CHI PHÍ CƠ HỘI", 40, 50, 24)
    white(ctx, "50.000đ hôm nay = ? ngày mai", 40, 80, 16)
    s.write_to_png(f"{OUT}/scene_02.png")

def scene_03():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.08,0.20,0.08), (0.12,0.30,0.12))
    draw_mc(ctx, 100, 210, 1.2)
    pts=[(180,280),(250,220),(320,150),(390,80)]
    ctx.set_line_width(3); ctx.set_source_rgb(0,0.85,0.45)
    for i in range(len(pts)-1): ctx.move_to(*pts[i]); ctx.line_to(*pts[i+1]); ctx.stroke()
    ctx.arc(390,80,6,0,2*math.pi); ctx.set_source_rgb(0.78,0.60,0.20); ctx.fill()
    gold(ctx, "1.3 TỶ", 380, 60, 28); s.write_to_png(f"{OUT}/scene_03.png")

def scene_04():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.10,0.10,0.25), (0.15,0.15,0.35))
    draw_mc(ctx, 520, 210, 0.9)
    ctx.set_line_width(2); ctx.set_source_rgb(0.78,0.60,0.20)
    ctx.move_to(250,160); ctx.line_to(200,210); ctx.line_to(200,290)
    ctx.line_to(380,290); ctx.line_to(380,210); ctx.line_to(330,160); ctx.close_path(); ctx.stroke()
    gold(ctx, "DÒNG TIỀN > TÀI SẢN", 30, 50, 24); s.write_to_png(f"{OUT}/scene_04.png")

def scene_05():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.15,0.10,0.20), (0.25,0.15,0.30))
    draw_mc(ctx, 320, 200, 1.3)
    gold(ctx, "TÀI SẢN", 80, 80, 24); gold(ctx, "TIÊU SẢN", 400, 80, 24)
    white(ctx, "Bỏ tiền vào túi", 60, 110, 15); white(ctx, "Lấy tiền khỏi túi", 400, 110, 15)
    s.write_to_png(f"{OUT}/scene_05.png")

def scene_06():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.25,0.10,0.10), (0.35,0.15,0.15))
    draw_mc(ctx, 100, 210, 1.1)
    ctx.set_source_rgb(0.78,0.60,0.20)
    ctx.move_to(320,250); ctx.line_to(360,250); ctx.line_to(340,200); ctx.close_path(); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgb(0.60,0.50,0.30)
    ctx.move_to(220,220); ctx.line_to(480,220); ctx.stroke()
    gold(ctx, "ĐÒN BẨY THÔNG MINH", 250, 50, 24); s.write_to_png(f"{OUT}/scene_06.png")

def scene_07():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.10,0.25,0.10), (0.15,0.35,0.15))
    draw_mc(ctx, 480, 210, 1.0)
    for i, t in enumerate(["1. Đòn bẩy tài chính","2. Đòn bẩy thời gian","3. Đòn bẩy hệ thống"]):
        white(ctx, t, 40, 110+i*45, 20)
    gold(ctx, "3 LOẠI ĐÒN BẨY", 40, 60, 26); s.write_to_png(f"{OUT}/scene_07.png")

def scene_08():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    gradient(ctx, (0.12,0.12,0.12), (0.20,0.18,0.20))
    draw_mc(ctx, 320, 200, 1.4)
    gold(ctx, "BIẾT VÀ LÀM", 220, 55, 28)
    white(ctx, "là hai chuyện khác nhau", 210, 85, 16)
    white(ctx, "Bắt đầu từ hôm nay!", 215, 310, 16)
    s.write_to_png(f"{OUT}/scene_08.png")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in [scene_01, scene_02, scene_03, scene_04, scene_05, scene_06, scene_07, scene_08]:
        fn()
    print(f"Done! {len(os.listdir(OUT))} scenes in {OUT}/")
