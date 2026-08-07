# YouTube Publishing Reference — Hidden Japan Series

## Japanese Titles (Emoji + Kanji template)

| Episode | Title template |
|---------|---------------|
| Yakushima | 🇯🇵 屋久島 - 縄文の森 \| 日本の隠れた風景 \| 睡眠用ドキュメンタリー |
| Aokigahara | 🇯🇵 青木ヶ原樹海 - 富士の神秘の森 \| 日本の隠れた風景 \| 睡眠用 |
| Food Science | 🇯🇵 和食の秘密 - 発酵と旨味の世界 \| 日本の食文化ドキュメンタリー |
| Zen Garden | 🇯🇵 禅の庭 - 枯山水の世界 \| 日本の心 \| 瞑想・睡眠用 |
| Sakura | 🇯🇵 桜 - 春の訪れ \| 日本の美しい花 \| 睡眠用映像 |

## Japanese Tags (mix JP + EN)

```
{kanji topic}, 日本, 旅行, ドキュメンタリー, 睡眠用BGM, 勉強用BGM,
{english topic}, japan travel, hidden japan, {specific location}
```

For Sakura example:
```
桜, 花見, 春, 日本, 京都, サクラ, 花吹雪, 日本の風景,
sakura, cherry blossom, japan spring, 睡眠用, リラックス, hidden japan
```

## Thumbnail text overlay commands

```bash
# Short title (1-3 chars) — fontsize 48
ffmpeg -y -i tn-raw.jpg \
  -vf "drawtext=text='桜':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.5:boxborderw=10" \
  tn.jpg

# Medium title (4-6 chars) — fontsize 36
ffmpeg -y -i tn-raw.jpg \
  -vf "drawtext=text='青木ヶ原':fontcolor=white:fontsize=36:x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.5:boxborderw=10" \
  tn.jpg

# Long title (7+ chars) — fontsize 28, two words
ffmpeg -y -i tn-raw.jpg \
  -vf "drawtext=text='和食の秘密':fontcolor=white:fontsize=36:x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.5:boxborderw=10" \
  tn.jpg
```

## Pexels video queries (verified)

| Topic | Query | Works? |
|-------|-------|:------:|
| Cherry blossom | `cherry blossom japan` | ✅ 4,753 results |
| Aokigahara | `aokigahara forest japan` or `japanese dense forest moss` | ✅ (avoid `mount fuji forest` — returns lake) |
| Food | `japanese food cooking` | ✅ |
| Zen garden | `japanese zen garden` | ✅ |
| Yakushima | `yakushima forest japan` | ✅ |

## Downloads folder on Android

Path: `/storage/emulated/0/Download/`
Access: open **Files** app → **Downloads** tab.

Copy pipeline:
```bash
cp ~/japan-channel/video-*.mp4 /storage/emulated/0/Download/
cp ~/japan-channel/thumbnails/tn-*.jpg /storage/emulated/0/Download/
cp ~/japan-channel/youtube_info.txt /storage/emulated/0/Download/
```

The user uploads manually from YouTube Studio app on their phone.
