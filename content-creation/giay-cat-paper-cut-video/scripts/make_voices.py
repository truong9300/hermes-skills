# -*- coding: utf-8 -*-
"""Sinh giong rieng tung nhan vat bang edge-tts + kiem tra tung doan.
Cau hinh: sua VOICES/SEGS ben duoi, HOAC dat file voices.json cung thu muc:
  {"voices": {"ke": ["vi-VN-NamMinhNeural","-8%","-10Hz"], ...},
   "segs": [[scene, "speaker_key", "Nhan phu de", "Cau thoai"], ...]}
Ket qua: voice/sNN_<speaker>.mp3 + voice/meta.json (render_v2.py doc file nay).
LUU Y: rate/pitch bat buoc co dau (+/-), vd "+0%"/"+0Hz" moi hop le.
"""
import asyncio, json, os, subprocess, sys
import edge_tts

BASE = os.path.dirname(os.path.abspath(__file__))
VOICES = {
    "ke":   ("vi-VN-NamMinhNeural", "-8%",  "-10Hz"),
    "tam":  ("vi-VN-HoaiMyNeural",  "-8%",  "+5Hz"),
    "cam":  ("vi-VN-HoaiMyNeural",  "+10%", "+38Hz"),
    "but":  ("vi-VN-NamMinhNeural", "-18%", "-35Hz"),
    "vua":  ("vi-VN-NamMinhNeural", "-2%",  "+15Hz"),
}
# (scene, speaker, label, text)
SEGS = [
    (1, "ke",  "",     "Ngày xưa, Tấm hiền lành ngày ngày ra ao bắt tép, còn Cám chỉ ngồi trên bờ phe phẩy quạt."),
    (1, "cam", "Cám",  "Chị Tấm ơi, đầu chị lấm, chị hụp cho sâu kẻo về mẹ mắng!"),
    (2, "ke",  "",     "Cám trút hết tép của chị vào giỏ mình rồi chạy về trước. Tấm nhìn giỏ trống, mắt rưng rưng."),
    (2, "tam", "Tấm",  "Cám ơi, sao em nỡ lấy hết tép của chị?"),
    (3, "ke",  "",     "Bỗng Ông Bụt hiện lên bên ao, hiền từ nói:"),
    (3, "but", "Bụt",  "Tấm ơi, con đừng khóc. Trong giỏ còn một con cá bống, con đem về nuôi ở giếng."),
    (4, "ke",  "",     "Tấm đem cá bống về nuôi ở giếng làng, ngày ngày gọi:"),
    (4, "tam", "Tấm",  "Bống bống bang bang, lên ăn cơm vàng cơm bạc nhà ta."),
    (5, "ke",  "",     "Đêm hội làng, Tấm diện áo đẹp đi hội, vô tình đánh rơi một chiếc giày thêu."),
    (5, "ke",  "",     "Nhà vua nhặt được, ngỡ ngàng nhìn theo."),
    (6, "ke",  "",     "Nhà vua cho ướm giày, vừa như in. Vua mừng rỡ nói:"),
    (6, "vua", "Vua",  "Đúng là nàng rồi! Mời nàng về cung cùng ta."),
]

def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(out.stdout.strip())

def mean_db(p):
    r = subprocess.run(["ffmpeg", "-i", p, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "mean_volume" in line:
            return float(line.split(":")[1].replace("dB", "").strip())
    return -99

async def one(i, spk, text, path):
    voice, rate, pitch = VOICES[spk]
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)
            if os.path.getsize(path) > 3000:
                return
        except Exception as e:
            print(f"  seg{i} retry {attempt}: {e}", flush=True)
            await asyncio.sleep(2 + attempt * 2)
    raise RuntimeError(f"seg{i} failed")

_cfg = os.path.join(BASE, "voices.json")
if os.path.exists(_cfg):
    _c = json.load(open(_cfg, encoding="utf-8"))
    VOICES = {k: tuple(v) for k, v in _c["voices"].items()}
    SEGS = [tuple(x) for x in _c["segs"]]

async def main():
    os.makedirs(os.path.join(BASE, "voice"), exist_ok=True)
    meta = []
    for i, (scene, spk, label, text) in enumerate(SEGS):
        path = os.path.join(BASE, "voice", f"s{i:02d}_{spk}.mp3")
        if not (os.path.exists(path) and os.path.getsize(path) > 3000):
            await one(i, spk, text, path)
        d, db = dur(path), mean_db(path)
        print(f"s{i:02d} canh{scene} {spk:4s} {d:5.2f}s mean {db:.1f}dB  {text[:45]}", flush=True)
        assert d > 0.8 and db > -45, f"seg {i} silent/short"
        meta.append({"i": i, "scene": scene, "spk": spk, "label": label,
                     "text": text, "file": os.path.relpath(path, BASE), "dur": d})
    json.dump(meta, open(os.path.join(BASE, "voice", "meta.json"), "w"), ensure_ascii=False, indent=1)
    print("OK", len(meta), "segments, tong voice", round(sum(m["dur"] for m in meta), 1), "s")

asyncio.run(main())
