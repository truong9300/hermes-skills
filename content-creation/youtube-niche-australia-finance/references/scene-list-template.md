# Scene List Template — Video Production

Use after generating all PixVerse/LTX clips for a video. Maps every `[VISUAL:]` from the script to its generated video URL so the user can efficiently edit in CapCut.

## Markdown Scene Table

```markdown
# [VIDEO TITLE] — SCENE LIST

**Model:** PixVerse V6 ($0.0053/clip)
**Tổng:** N clips = ~$N.NN
**TTS:** Đã gen sẵn

## SECTION NAME (start_time - end_time)

| Scene | Time | Description | URL |
|:-----:|:----:|-------------|-----|
| 1 | 00:00 | Brief visual description | https://... |
| 2 | 00:10 | ... | https://... |
```

## Editing Instructions Block (paste below the table)

```markdown
## HƯỚNG DẪN EDIT TRONG CAPCUT

1. **Import TTS audio** (2 files .ogg) làm track chính
2. **Import N clip PixVerse** theo thứ tự scene list
3. **Căn chỉnh** mỗi clip vào đúng vị trí dựa vào thời gian trong script
4. **Thêm text overlay** cho số liệu quan trọng (trong CapCut: Text → Add)
5. **Thêm background music** (CapCut thư viện: search "corporate", "cinematic")
6. **Export**: 1080p, 30fps, MP4

**Mẹo:** Không cần transition cầu kỳ — cut thẳng là style documentary.
```

## Prompt Generation Pattern

Each scene prompt should follow this structure:
```
[Subject/Scene description], [style cue], [color scheme], [quality tag]
```

Example:
- Bad: "money into super account"
- Good: "Animation of Australian dollar coins flying into a glowing superannuation account icon, gold and blue color scheme, cinematic financial documentary style, 4K quality"

Style cues that work with PixVerse V6 for finance documentaries:
- "cinematic financial documentary style"
- "clean corporate infographic style"
- "professional documentary quality"
- "warm golden lighting, dark background"
- "split screen comparison visual"
- "animated data visualization"
