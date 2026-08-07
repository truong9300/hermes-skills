#!/usr/bin/env python3
"""
OpenClaw: Tạo video VOX tài chính "Cần bao nhiêu vốn để có 5 triệu/tháng"
Chạy trên Windows, dùng Cairo + Pillow + Edge TTS

Cách chạy:
  pip install edge-tts pillow cairocffi requests
  python make-finance-video.py
"""
import os, math, subprocess, time, random, requests, asyncio
from PIL import Image, ImageDraw, ImageFilter
import cairocffi as cairo

W, H = 540, 960
FPS = 30
FONT = "Bangers"
OUTPUT = "C:\\finance-video.mp4"
DIR = "C:\\finance_frames"
BG_DIR = "C:\\finance_bg"
OVAL_DIR = "C:\\finance_oval"
PAPER_DIR = "C:\\paper_bg"
AUDIO = "C:\\finance-audio.mp3"
MUSIC = "C:\\bg-music.mp3"

# === 1. DOWNLOAD IMAGES ===
os.makedirs(BG_DIR, exist_ok=True)
PEXELS_KEY = "lotW8TmTEoCJJWfXlt95xjkKvVj5XTFzD6lji013D8mlohSaVkyhuT8h"
queries = ["savings money", "rental property", "small business", "freelance work",
           "investment portfolio", "passive income", "money growth", "financial freedom",
           "real estate investment", "stock market", "cash flow", "budget planning"]
h = {"Authorization": PEXELS_KEY}
ua = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.pexels.com/"}
for q in queries:
    r = requests.get(f"https://api.pexels.com/v1/search?query={q}&per_page=1&orientation=portrait", headers=h, timeout=15)
    if r.status_code != 200: continue
    ps = r.json().get("photos", [])
    if not ps: continue
    d = requests.get(ps[0]["src"]["large"], headers=ua, timeout=15)
    if d.status_code != 200: continue
    with open(os.path.join(BG_DIR, q.replace(" ","_")+".jpg"), "wb") as f: f.write(d.content)
    print(f"✅ {q}")

# === 2. TTS NAM MINH ===
text = "Muốn có dòng tiền 5 triệu mỗi tháng, cần bao nhiêu vốn? Câu trả lời là tùy vào cổ máy bạn chọn. Gửi tiết kiệm lãi 5%, cần 1 tỷ 2. Cho thuê nhà, cần tài sản khoảng 1 tỷ. Kinh doanh nhỏ, chỉ cần vài chục triệu. Nhưng đổi lại là công sức và rủi ro. Đây là tam giác dòng tiền: vốn, công sức, rủi ro. Muốn giảm một góc, phải tăng hai góc kia. Không có cổ máy nào vừa ít vốn, vừa nhàn, vừa an toàn. Vốn càng ít, bạn càng phải dùng chính mình. Thời gian, kỹ năng, khả năng bán hàng. Khi vốn lớn dần, tiền mới làm việc thay bạn. Đừng chờ có 1 tỷ mới bắt đầu. Đừng có 50 triệu mà lao vào kèo hứa lời 5 triệu. Hãy xây dòng tiền phù hợp với vốn bạn có."
print("Tạo giọng Nam Minh...")
async def gen():
    import edge_tts
    await edge_tts.Communicate(text, 'vi-VN-NamMinhNeural').save(AUDIO)
asyncio.run(gen())

r = subprocess.run(["ffprobe","-i",AUDIO,"-show_entries","format=duration","-v","quiet","-of","csv=p=0"],capture_output=True,text=True)
DUR = float(r.stdout.strip()); TOTAL = int(DUR*FPS)
print(f"Độ dài: {DUR}s = {TOTAL} frames")

# === 3. OVAL CUTOUTS ===
os.makedirs(OVAL_DIR, exist_ok=True)
for f in os.listdir(BG_DIR):
    if not f.endswith('.jpg'): continue
    img = Image.open(os.path.join(BG_DIR, f)).convert("RGB")
    w, h = img.size; m = int(w*0.05)
    mask = Image.new("L", (w,h), 0)
    ImageDraw.Draw(mask).ellipse([m,m,w-m,h-m], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=12))
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    rgba.resize((380,380), Image.LANCZOS).save(os.path.join(OVAL_DIR, f.replace(".jpg",".png")))

# === 4. RENDER ===
cutouts = []
for f in sorted(os.listdir(OVAL_DIR)):
    if not f.endswith('.png'): continue
    try:
        pil = Image.open(os.path.join(OVAL_DIR, f)).convert("RGBA").resize((380,380), Image.LANCZOS)
        r,g,b,a = pil.split()
        arr = bytearray(Image.merge("RGBA", (b,g,r)).tobytes())
        cutouts.append(cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, 380, 380))
    except: cutouts.append(None)

os.makedirs(PAPER_DIR, exist_ok=True)
for q in ["paper texture beige", "kraft paper texture", "scrapbook paper", "vintage paper texture"]:
    r = requests.get(f"https://api.pexels.com/v1/search?query={q}&per_page=1&orientation=portrait", headers=h, timeout=15)
    if r.status_code != 200: continue
    ps = r.json().get("photos", [])
    if not ps: continue
    d = requests.get(ps[0]["src"]["large"], headers=ua, timeout=15)
    if d.status_code != 200: continue
    with open(os.path.join(PAPER_DIR, q.replace(" ","_")+".jpg"), "wb") as f: f.write(d.content)

papers = []
for p in sorted(os.listdir(PAPER_DIR)):
    try:
        pil = Image.open(os.path.join(PAPER_DIR, p)).convert("RGB").resize((W,H), Image.LANCZOS)
        r,g,b = pil.split()
        s = cairo.ImageSurface.create_for_data(bytearray(Image.merge("RGB",(b,g,r)).tobytes()), cairo.FORMAT_RGB24, W, H)
        papers.append(s)
    except: papers.append(None)

# === PHẦN RENDER VÀ GHÉP GIỐNG HỆT render-finance.py ===
# (Copy từ render-finance.py từ dòng "Scenes" đến hết)
print(f"Render {TOTAL} frames...")
COLORS = [(0.20,0.55,0.30),(0.78,0.31,0.20),(0.24,0.31,0.47),(0.82,0.65,0.16),(0.31,0.55,0.24),(0.70,0.35,0.15)]
scenes = [
    (0,5,"Muốn có dòng tiền 5 triệu mỗi tháng, cần bao nhiêu vốn?","5 TRIỆU/THÁNG",0),
    (5,10,"Câu trả lời: tùy vào cổ máy bạn chọn.","TÙY CỔ MÁY",1),
    (10,15,"Gửi tiết kiệm lãi 5%: cần 1 tỷ 2.","TIẾT KIỆM",0),
    (15,20,"Cho thuê nhà: cần tài sản khoảng 1 tỷ.","CHO THUÊ",2),
    (20,25,"Kinh doanh nhỏ: chỉ cần vài chục triệu.","KINH DOANH",3),
    (25,30,"Đây là tam giác dòng tiền: Vốn - Công sức - Rủi ro.","TAM GIÁC",4),
    (30,35,"Muốn giảm một góc, phải tăng hai góc kia.","ĐÁNH ĐỔI",5),
    (35,40,"Vốn càng ít, bạn càng phải dùng chính mình.","DÙNG CHÍNH MÌNH",6),
    (40,45,"Kỹ năng, thời gian, khả năng bán hàng.","KỸ NĂNG",7),
    (45,50,"Khi vốn lớn dần, tiền mới làm việc thay bạn.","TIỀN LÀM VIỆC",8),
    (50,55,"Đừng chờ có 1 tỷ mới bắt đầu.","BẮT ĐẦU NGAY",9),
    (55,60,"Hãy xây dòng tiền phù hợp với vốn bạn có.","XÂY DỰNG",10),
]

def rough_rect(ctx, x, y, w, h, seed=0):
    random.seed(seed)
    ctx.new_path()
    ctx.move_to(x+random.randint(-2,2), y+random.randint(-2,2))
    ctx.line_to(x+w+random.randint(-2,2), y+random.randint(-2,2))
    ctx.line_to(x+w+random.randint(-2,2), y+h+random.randint(-2,2))
    ctx.line_to(x+random.randint(-2,2), y+h+random.randint(-2,2)); ctx.close_path()

for fn in range(TOTAL):
    tg = fn/TOTAL; sec = fn/FPS
    cu = scenes[-1]; bi = len(scenes)-1
    for i,s in enumerate(scenes):
        if s[0]<=sec<s[1]: cu=s; bi=i; break
    ss,se,txt,title,ci = cu
    sp = max(0, min(1, (sec-ss)/(se-ss))); c = COLORS[ci%len(COLORS)]
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surface)
    if bi<len(papers) and papers[bi]: ctx.set_source_surface(papers[bi],0,0)
    else: ctx.set_source_rgb(0.96,0.94,0.90)
    ctx.paint()
    if ci<len(cutouts) and cutouts[ci]:
        tx,ty=W-400,H//2-200
        sf = 0
        if sp<0.25: sf=(sp/0.25)**2
        elif sp>0.85: sf=((1-sp)/0.15)**2
        else: sf=1
        sx=int(sf*8*math.sin(sec*0.5+bi)); sy=int(sf*8*math.cos(sec*0.3+bi))
        if sp<0.25: ft=1-(1-sp/0.25)**3; ix=tx+int((1-ft)*200)+sx; iy=ty+sy
        elif sp>0.85: ft=((sp-0.85)/0.15)**2; ix=tx-int(ft*500)+sx; iy=ty+sy*(1-ft*0.5)
        else: ix,iy=tx+sx,ty+sy
        ctx.save(); ctx.translate(ix,iy); ctx.rotate(sf*0.015*math.sin(sec*0.5+bi))
        fa = min(1,sp/0.12) if sp<0.25 else (1 if sp<0.85 else max(0,(1-sp)/0.12))
        ctx.set_source_surface(cutouts[ci],0,0)
        if fa<1: ctx.paint_with_alpha(fa)
        else: ctx.paint()
        ctx.restore()
    ty2=int(H*0.04)
    ctx.save(); rough_rect(ctx,8,ty2,W-16,50,bi*10); ctx.set_source_rgba(*c,0.85); ctx.fill(); ctx.restore()
    ctx.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    zoom=0.5+0.5*min(1,sp/0.2) if sp<0.2 else 1
    ctx.save(); ctx.translate(W//2,ty2+27); ctx.scale(zoom,zoom); ctx.set_font_size(36)
    xb,yb,tw,th,xa,ya=ctx.text_extents(title); ctx.move_to(-tw/2,th/2)
    ctx.set_source_rgb(1,1,1); ctx.show_text(title); ctx.restore()
    ctx.save(); ctx.arc(50,int(H*0.20),30,0,2*math.pi); ctx.set_source_rgba(*c,0.7); ctx.fill(); ctx.restore()
    ctx.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    nt=str(bi+1); ctx.set_font_size(28); xb,yb,nw,nh,xa,ya=ctx.text_extents(nt)
    ctx.move_to(50-nw/2,int(H*0.20)+nh/2); ctx.show_text(nt)
    if sp>0.3:
        aa=min(1,(sp-0.3)/0.3)*180; ctx.set_source_rgba(*c,aa/255); ctx.set_line_width(2.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(83,int(H*0.20)+5); ctx.line_to(125,int(H*0.37)); ctx.stroke()
        ang=math.atan2(int(H*0.37)-int(H*0.20)-5,125-83)
        for sd in [-0.5,0.5]: ctx.move_to(125,int(H*0.37)); ctx.line_to(125-12*math.cos(ang+sd),int(H*0.37)-12*math.sin(ang+sd)); ctx.stroke()
    fade=min(1,(sec-ss)*3); alpha=fade*0.9
    lines=[]
    for l in txt.split('\n'):
        while len(l)>25: at=l.rfind(' ',0,25); at=at if at>=0 else 25; lines.append(l[:at].strip()); l=l[at:].strip()
        if l: lines.append(l)
    if len(lines)>3: lines=lines[:3]; lines[-1]=lines[-1][:-3]+'...'
    by=int(H*0.63); bh=len(lines)*34+34
    ctx.save(); rough_rect(ctx,8,by,W-16,bh,bi*10+1); ctx.set_source_rgba(1,1,1,0.8); ctx.fill(); ctx.restore()
    ctx.set_source_rgba(0.16,0.14,0.12,alpha); ctx.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL)
    slide=int((1-sp)*20) if sp<0.3 else 0
    for li,l in enumerate(lines): ctx.set_font_size(26); xb,yb,lw,lh,xa,ya=ctx.text_extents(l); ctx.move_to(W/2-lw/2,by+22+li*34+lh/2+slide); ctx.show_text(l)
    pw=int((W-70)*tg); py=H-25
    ctx.set_source_rgba(*c,0.8); ctx.rectangle(35,py,pw,3); ctx.fill()
    ctx.set_source_rgba(0.78,0.76,0.73,0.5); ctx.rectangle(35+pw,py,W-70-pw,3); ctx.fill()
    surface.write_to_png(os.path.join(DIR,f"frame_{fn:05d}.png")); surface.finish()
    if fn%60==0: print(f"  {fn}/{TOTAL}({int(fn/TOTAL*100)}%)")

# === 5. GHÉP VIDEO ===
print("Stitching...")
subprocess.run(["ffmpeg","-y","-framerate","30","-i",os.path.join(DIR,"frame_%05d.png"),
    "-i",AUDIO,"-i",MUSIC,"-filter_complex","[1:a][2:a]amix=inputs=2:duration=first:weights=1 0.15[audio]",
    "-c:v","libx264","-crf","20","-preset","fast","-vf","scale=1080:1920",
    "-map","0:v","-map","[audio]","-c:a","aac","-shortest","-pix_fmt","yuv420p",OUTPUT], capture_output=True)
import shutil
try: shutil.rmtree(DIR)
except: pass
print(f"✅ Video: {OUTPUT}")
print("📁 File tại C:\\finance-video.mp4")
