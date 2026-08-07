#!/usr/bin/env python3
"""
sync_video.py — Ghép voice AI + hình ảnh/video AI khớp thời gian tự động,
theo quy ước dựng phim chuyên nghiệp:

  - Cắt cứng (hard cut) mặc định giữa các scene, đúng khớp độ dài voice thật.
  - Dissolve (crossfade) chỉ áp dụng ở ranh giới chương lớn (transition=dissolve
    trong manifest) — không lạm dụng ở mọi cảnh.
  - Nhạc nền tự động "duck" (hạ âm lượng) khi có giọng nói, tự nhấc lại khi
    voice lặng (sidechain compression), thay vì volume cố định.
  - Caption cháy sẵn (burned-in), style đậm/tương phản cao, khớp đúng từng
    scene (tuỳ chọn qua cột caption_text).

Yêu cầu: ffmpeg + ffprobe trong PATH. Python 3.8+, không cần thư viện ngoài.

Cách dùng:
    1) Tạo khung manifest mẫu:
         python3 sync_video.py init-manifest manifest.csv --scenes 30

    2) Điền vào manifest.csv: visual_file/audio_file thật, effect (Ken Burns),
       transition (cut/dissolve — dissolve = cảnh này mờ chuyển vào từ cảnh
       trước, chỉ dùng ở ranh giới chương), caption_text (tuỳ chọn).

    3) Ghép video:
         python3 sync_video.py build manifest.csv output/final.mp4 \
             --captions --music background.mp3

Manifest CSV (header bắt buộc):
    scene,visual_type,visual_file,audio_file,effect,transition,caption_text
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap

RESOLUTION = (1920, 1080)
FPS = 30
SUPERSAMPLE = (3840, 2160)  # scale ảnh lên trước khi zoompan để đỡ giật/vỡ nét
DEFAULT_DISSOLVE = 0.4      # giây — chuẩn ngành cho dissolve chuyển chương (0.3-0.5s)


def run(cmd):
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            "Lệnh ffmpeg/ffprobe thất bại:\n"
            + " ".join(cmd)
            + "\n--- stderr ---\n"
            + result.stderr[-4000:]
        )
    return result.stdout


def check_tools():
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            sys.exit(f"Không tìm thấy '{tool}' trong PATH. Cài ffmpeg trước (apt install ffmpeg).")


def get_duration(path):
    out = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ])
    return float(out.strip())


def zoompan_filter(effect, duration, fps=FPS):
    w, h = RESOLUTION
    sw, sh = SUPERSAMPLE
    total_frames = max(1, int(round(duration * fps)))
    max_zoom = 1.08

    effect = (effect or "none").strip().lower()
    if effect in ("", "none"):
        z = "1"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif effect == "zoom_in":
        z = f"min(zoom+{(max_zoom - 1) / total_frames:.8f},{max_zoom})"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif effect == "zoom_out":
        z = f"if(eq(on,1),{max_zoom},max(zoom-{(max_zoom - 1) / total_frames:.8f},1))"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif effect == "pan_left":
        z = "1.06"
        x = f"(iw-iw/zoom)*(1-on/{total_frames})"
        y = "ih/2-(ih/zoom/2)"
    elif effect == "pan_right":
        z = "1.06"
        x = f"(iw-iw/zoom)*(on/{total_frames})"
        y = "ih/2-(ih/zoom/2)"
    elif effect == "pan_up":
        z = "1.06"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*(1-on/{total_frames})"
    elif effect == "pan_down":
        z = "1.06"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*(on/{total_frames})"
    else:
        raise ValueError(f"Effect không hợp lệ: {effect!r}")

    return (
        f"scale={sw}:{sh},"
        f"zoompan=z='{z}':d={total_frames}:s={w}x{h}:fps={fps}:x='{x}':y='{y}',"
        f"format=yuv420p"
    )


def build_image_scene(image_path, audio_path, duration, effect, out_path):
    vf = zoompan_filter(effect, duration)
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", image_path,
        "-i", audio_path,
        "-vf", vf,
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        out_path,
    ]
    run(cmd)


def build_video_scene(video_path, audio_path, duration, out_path):
    w, h = RESOLUTION
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", video_path,
        "-i", audio_path,
        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=yuv420p",
        "-t", f"{duration:.3f}",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k",
        out_path,
    ]
    run(cmd)


def read_manifest(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"scene", "visual_type", "visual_file", "audio_file", "effect"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"Manifest thiếu cột: {missing}. Cần tối thiểu: {sorted(required)}")
        for row in reader:
            if not row["scene"].strip():
                continue
            row.setdefault("transition", "cut")
            row.setdefault("caption_text", "")
            if not row.get("transition", "").strip():
                row["transition"] = "cut"
            rows.append(row)
    return rows


def cmd_init_manifest(args):
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["scene", "visual_type", "visual_file", "audio_file", "effect", "transition", "caption_text"])
        for i in range(1, args.scenes + 1):
            writer.writerow([
                i, "image", f"images/{i:02d}.jpg", f"audio/{i:02d}.mp3",
                "zoom_in", "cut", "",
            ])
    print(
        f"Đã tạo {args.output} với {args.scenes} scene.\n"
        f"- Sửa visual_file/audio_file cho đúng file thật.\n"
        f"- Đặt transition=dissolve CHỈ ở scene mở đầu 1 chương mới (không lạm dụng).\n"
        f"- Điền caption_text nếu muốn burn caption cho scene đó (để trống = không caption)."
    )


# ---------- Timeline & caption helpers ----------

def compute_timeline(durations, transitions, dissolve_dur):
    """Trả về list (start, end) trên timeline OUTPUT cuối cùng, đã trừ phần overlap dissolve."""
    starts, ends = [], []
    for i, d in enumerate(durations):
        if i == 0:
            s = 0.0
        elif transitions[i] == "dissolve":
            s = ends[i - 1] - dissolve_dur
        else:
            s = ends[i - 1]
        e = s + d
        starts.append(s)
        ends.append(e)
    return starts, ends


def compute_caption_timeline(starts, ends, transitions, dissolve_dur):
    """Cắt caption tại điểm giữa mỗi dissolve để 2 caption không bao giờ đè lên nhau,
    kể cả khi video đang crossfade 2 hình chồng nhau."""
    cap_starts = list(starts)
    cap_ends = list(ends)
    for i in range(1, len(starts)):
        if transitions[i] == "dissolve":
            midpoint = starts[i] + dissolve_dur / 2
            cap_ends[i - 1] = min(cap_ends[i - 1], midpoint)
            cap_starts[i] = max(cap_starts[i], midpoint)
    return cap_starts, cap_ends


def ass_timestamp(seconds):
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def wrap_caption(text, width=38):
    lines = textwrap.wrap(text, width=width, break_long_words=False)
    return r"\N".join(lines[:2]) if lines else ""


def write_ass_captions(rows, starts, ends, out_path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial Black,72,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for row, start, end in zip(rows, starts, ends):
        text = (row.get("caption_text") or "").strip()
        if not text:
            continue
        lines.append(
            f"Dialogue: 0,{ass_timestamp(start)},{ass_timestamp(end)},Caption,,0,0,0,,{wrap_caption(text)}\n"
        )
    with open(out_path, "w", encoding="utf-8") as f:
        f.writelines(lines)


# ---------- Build pipeline ----------

def build_blocks(rows, scene_clip_paths, durations, tmpdir):
    """Gom các scene 'cut' liên tiếp thành 1 block (concat nhanh, giữ nguyên hard cut).
    Một block mới bắt đầu khi transition == 'dissolve'."""
    blocks = []
    current = [0]
    for i in range(1, len(rows)):
        if rows[i]["transition"] == "dissolve":
            blocks.append(current)
            current = [i]
        else:
            current.append(i)
    blocks.append(current)

    block_paths = []
    for bi, indices in enumerate(blocks):
        if len(indices) == 1:
            block_paths.append(scene_clip_paths[indices[0]])
            continue
        concat_list = os.path.join(tmpdir, f"block_{bi:03d}_list.txt")
        with open(concat_list, "w", encoding="utf-8") as f:
            for idx in indices:
                f.write(f"file '{scene_clip_paths[idx]}'\n")
        block_out = os.path.join(tmpdir, f"block_{bi:03d}.mp4")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c", "copy", block_out])
        block_paths.append(block_out)

    block_durations = [sum(durations[i] for i in indices) for indices in blocks]
    return block_paths, block_durations


def join_blocks_with_dissolve(block_paths, block_durations, dissolve_dur, out_path):
    if len(block_paths) == 1:
        shutil.copy(block_paths[0], out_path)
        return

    inputs = []
    for p in block_paths:
        inputs += ["-i", p]

    filter_parts = []
    v_label = "0:v"
    a_label = "0:a"
    merged_duration = block_durations[0]

    for i in range(1, len(block_paths)):
        offset = max(0.0, merged_duration - dissolve_dur)
        v_out = f"v{i}"
        a_out = f"a{i}"
        filter_parts.append(
            f"[{v_label}][{i}:v]xfade=transition=fade:duration={dissolve_dur:.3f}:offset={offset:.3f}[{v_out}]"
        )
        filter_parts.append(
            f"[{a_label}][{i}:a]acrossfade=d={dissolve_dur:.3f}[{a_out}]"
        )
        v_label, a_label = v_out, a_out
        merged_duration = merged_duration + block_durations[i] - dissolve_dur

    filter_complex = ";".join(filter_parts)
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", filter_complex,
        "-map", f"[{v_label}]", "-map", f"[{a_label}]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k",
        out_path,
    ]
    run(cmd)


def burn_captions(in_path, ass_path, out_path):
    escaped = ass_path.replace("\\", "/").replace(":", "\\:")
    cmd = [
        "ffmpeg", "-y", "-i", in_path,
        "-vf", f"ass={escaped}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "copy",
        out_path,
    ]
    run(cmd)


def mix_music_ducked(in_path, music_path, music_db, out_path):
    """Sidechain ducking: nhạc tự hạ khi có voice, tự nhấc lại khi voice lặng."""
    filter_complex = (
        f"[1:a]volume={music_db}dB[mus];"
        f"[mus][0:a]sidechaincompress=threshold=0.08:ratio=8:attack=5:release=300:makeup=1[ducked];"
        f"[0:a][ducked]amix=inputs=2:duration=first:normalize=0[aout]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", in_path,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex", filter_complex,
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        out_path,
    ]
    run(cmd)


def cmd_build(args):
    check_tools()
    rows = read_manifest(args.manifest)
    if not rows:
        sys.exit("Manifest rỗng.")
    rows[0]["transition"] = "cut"  # scene đầu tiên không thể dissolve từ đâu cả

    with tempfile.TemporaryDirectory(prefix="sync_video_") as tmpdir:
        scene_clip_paths = []
        durations = []

        for row in rows:
            scene_id = row["scene"].strip()
            visual_type = row["visual_type"].strip().lower()
            visual_file = row["visual_file"].strip()
            audio_file = row["audio_file"].strip()
            effect = row.get("effect", "none")

            if not os.path.isfile(audio_file):
                sys.exit(f"[scene {scene_id}] Không thấy audio file: {audio_file}")
            if not os.path.isfile(visual_file):
                sys.exit(f"[scene {scene_id}] Không thấy visual file: {visual_file}")

            duration = get_duration(audio_file)
            durations.append(duration)
            out_path = os.path.join(tmpdir, f"scene_{int(scene_id):04d}.mp4")

            print(f"[scene {scene_id}] {visual_type} | {duration:.2f}s | effect={effect} | transition={row['transition']}")

            if visual_type == "image":
                build_image_scene(visual_file, audio_file, duration, effect, out_path)
            elif visual_type == "video":
                build_video_scene(visual_file, audio_file, duration, out_path)
            else:
                sys.exit(f"[scene {scene_id}] visual_type không hợp lệ: {visual_type!r} (chỉ image/video)")

            scene_clip_paths.append(out_path)

        transitions = [r["transition"] for r in rows]

        block_paths, block_durations = build_blocks(rows, scene_clip_paths, durations, tmpdir)
        print(f"Đã gom {len(rows)} scene thành {len(block_paths)} block (dissolve chỉ ở ranh giới chương).")

        joined_path = os.path.join(tmpdir, "joined.mp4")
        join_blocks_with_dissolve(block_paths, block_durations, args.dissolve, joined_path)

        current = joined_path

        if args.captions:
            has_captions = any((r.get("caption_text") or "").strip() for r in rows)
            if not has_captions:
                print("Cảnh báo: --captions bật nhưng không có caption_text nào trong manifest, bỏ qua.")
            else:
                starts, ends = compute_timeline(durations, transitions, args.dissolve)
                cap_starts, cap_ends = compute_caption_timeline(starts, ends, transitions, args.dissolve)
                ass_path = os.path.join(tmpdir, "captions.ass")
                write_ass_captions(rows, cap_starts, cap_ends, ass_path)
                captioned_path = os.path.join(tmpdir, "captioned.mp4")
                burn_captions(current, ass_path, captioned_path)
                current = captioned_path
                print("Đã burn caption.")

        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

        if args.music:
            if not os.path.isfile(args.music):
                sys.exit(f"Không thấy music file: {args.music}")
            print(f"Trộn nhạc nền (sidechain auto-duck theo voice): {args.music}")
            mix_music_ducked(current, args.music, args.music_volume, args.output)
        else:
            shutil.copy(current, args.output)

        total_duration = sum(durations)
        print(f"\nXong. Tổng thời lượng voice: {total_duration:.1f}s (~{total_duration/60:.1f} phút)")
        print(f"Video output: {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-manifest", help="Tạo file manifest.csv mẫu")
    p_init.add_argument("output", help="Đường dẫn file CSV sẽ tạo")
    p_init.add_argument("--scenes", type=int, default=10, help="Số scene (mặc định 10)")
    p_init.set_defaults(func=cmd_init_manifest)

    p_build = sub.add_parser("build", help="Ghép video từ manifest, khớp thời gian voice")
    p_build.add_argument("manifest", help="File manifest.csv")
    p_build.add_argument("output", help="File video output (.mp4)")
    p_build.add_argument("--dissolve", type=float, default=DEFAULT_DISSOLVE,
                          help=f"Độ dài dissolve giữa các chương (giây), mặc định {DEFAULT_DISSOLVE}")
    p_build.add_argument("--captions", action="store_true", help="Burn caption từ cột caption_text")
    p_build.add_argument("--music", help="File nhạc nền (mp3/wav), tuỳ chọn")
    p_build.add_argument("--music-volume", type=float, default=-14.0,
                          help="Volume nhạc nền TRƯỚC khi auto-duck (dB), mặc định -14")
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
