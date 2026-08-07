# Japanese YouTube SEO — Hidden Japan Channel

## Title template (confirmed working)

```
🇯🇵 {Kanji Topic} - {Poetic Subtitle} | 隠された日本 | {Niche Suffix}
```

### Examples from actual uploads

| Episode | Title | Niche |
|---------|-------|-------|
| Yakushima | 🇯🇵 屋久島 - 縄文の森 | 日本の隠れた風景 |
| Aokigahara | 🇯🇵 青木ヶ原樹海 - 富士の神秘の森 | 睡眠用 |
| Food | 🇯🇵 和食の秘密 - 発酵と旨味の世界 | ドキュメンタリー |
| Zen | 🇯🇵 禅の庭 - 枯山水の世界 | 瞑想・睡眠用 |
| Sakura | 🇯🇵 桜 - 春の訪れ | 睡眠用映像 |

### Niche suffixes by use case

| Use case | Suffix | Example |
|----------|--------|---------|
| Sleep | 睡眠用, 睡眠用映像, 睡眠用BGM | `... \| 睡眠用映像` |
| Study | 勉強用, 勉強用BGM | `... \| 勉強用BGM` |
| Documentary | ドキュメンタリー | `... \| ドキュメンタリー` |
| Meditation | 瞑想, リラックス | `... \| 瞑想用` |

## Description template

```
{2-3 sentence poetic intro in Japanese}

【目次】
0:00 {Section 1}
{timestamp} {Section 2}
...

【使用音楽】
フリーBGM

#ハッシュタグ
```

## Tags (12-15 tags, Japanese + English mix)

Primary tag order: topic kanji → 日本 → category → location → English equiv → niche keywords

Example (Sakura):
```
桜, 花見, 春, 日本, 京都, サクラ, 花吹雪, 日本の風景,
sakura, cherry blossom, japan spring, 睡眠用, リラックス, hidden japan
```

## Per-video info file

Store all videos' metadata in one `youtube_info.txt` per channel:

```
## === VIDEO N: {Topic} ===
File: video-NN-name.mp4

Title:
🇯🇵 {Title}

Description:
{Description}

Tags:
{tag1, tag2, ...}
```

Copy to phone Downloads alongside videos:
```bash
cp youtube_info.txt /storage/emulated/0/Download/
cp thumbnails/tn-*.jpg /storage/emulated/0/Download/
```
