#!/usr/bin/env python3
"""
Build word-level karaoke ASS from faster-whisper words.json + original script text.
Dùng cho video tin tức word-highlight (chữ sáng từng từ theo giọng đọc).

Nguồn gốc: session 2026-07-31, video AI news 43s. Đã fix 4 pitfall:
  1. ASS màu BGR (AABBGGRR): &H003DA3E8 = vàng gold (KHÔNG phải &H00E8A33D = xanh!)
  2. Chia từ theo INDEX, không match chuỗi (từ trùng gây nhiều dòng cùng hiển thị)
  3. Ép thời gian tuần tự không chồng (row sau start >= row trước end)
  4. MAX_CHARS <= 22 (29 ký tự font 40 bị libass wrap thành 2 dòng)

Usage:
  python3 build_word_ass.py <words.json> <script.txt> <output.ass> [w] [h]
  words.json: [{"word","start","end"}] từ faster-whisper (vad_filter=False!)
  script.txt: text gốc, mỗi dòng = 1 câu (edge-tts script — text CHUẨN)
"""
import json, sys, re
from pathlib import Path

words = json.load(open(sys.argv[1]))
script = [s.strip() for s in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if s.strip()]
out_path = sys.argv[3]
W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1280, 720)

total_end = words[-1]["end"]
FONT_SIZE = 40
MAX_CHARS = 22  # <=22 mới an toàn, 29+ bị libass wrap

# Map dòng script -> khoảng thời gian theo tỷ lệ ký tự
total_chars = sum(len(s) for s in script)
ranges = []
t = 0.0
for s in script:
    dur = total_end * len(s) / total_chars
    ranges.append((t, t + dur))
    t += dur

# word_times cộng dồn không chồng: (word, start, end, sentence_idx)
all_wt = []
for li, sline in enumerate(script):
    sw = sline.split()
    r_start, r_end = ranges[li]
    seg_dur = max(0.5, r_end - r_start)
    total_c = sum(len(w) for w in sw)
    tt = r_start
    for w in sw:
        wdur = seg_dur * len(w) / total_c
        all_wt.append((w, tt, tt + wdur, li))
        tt += wdur

def split_indices(n_words, max_chars, word_list):
    rows, cur, cur_len = [], [], 0
    for i, w in enumerate(word_list):
        l = len(w) + 1
        if cur_len + l > max_chars and cur:
            rows.append(cur); cur = [i]; cur_len = l
        else:
            cur.append(i); cur_len += l
    if cur:
        rows.append(cur)
    return rows

lines = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
    "WrapStyle: 2", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    f"Style: Active,DejaVu Sans,{FONT_SIZE},&H00FFFFFF,&H003DA3E8,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,2,2,40,40,40,1",
    "",
    "[Events]",
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]

def ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

by_sentence = {}
for wt in all_wt:
    by_sentence.setdefault(wt[3], []).append(wt)

n_ass = 0
prev_row_end = 0.0
for li in range(len(script)):
    sent_words = by_sentence.get(li, [])
    if not sent_words:
        continue
    word_list = [wt[0] for wt in sent_words]
    row_groups = split_indices(len(word_list), MAX_CHARS, word_list)
    nrows = len(row_groups)
    for ri, idx_group in enumerate(row_groups):
        row_start = sent_words[idx_group[0]][1]
        row_end = sent_words[idx_group[-1]][2]
        if row_start < prev_row_end:
            row_start = prev_row_end
        if row_end < row_start + 0.1:
            row_end = row_start + 0.1
        prev_row_end = row_end
        y = H // 2 - (nrows - 1) * (FONT_SIZE + 8) // 2 + ri * (FONT_SIZE + 8)
        kt = ""
        for i in idx_group:
            w, ws, we, _ = sent_words[i]
            dur = max(0.05, we - ws)
            kt += "{\\kf" + str(int(dur * 100)) + "}" + w + " "
        lines.append(f"Dialogue: 0,{ts(row_start)},{ts(row_end)},Active,,0,0,0,,{{\\an5\\pos({W//2},{y})}}{kt.strip()}")
        n_ass += 1

Path(out_path).write_text("\n".join(lines) + "\n", encoding="utf-8")

# Verify: đếm overlaps giữa Dialogue liên tiếp
durs = []
for l in lines:
    if l.startswith("Dialogue:"):
        m = re.match(r"Dialogue: 0,(\d+):(\d+):([\d.]+),(\d+):(\d+):([\d.]+)", l)
        if m:
            s = int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))
            e = int(m.group(4))*3600 + int(m.group(5))*60 + float(m.group(6))
            durs.append((s, e))
overlaps = sum(1 for i in range(len(durs)-1) if durs[i][1] > durs[i+1][0] + 0.05)
print(f"ASS: {n_ass} dòng, {len(words)} từ, overlaps={overlaps} (phải = 0)")
