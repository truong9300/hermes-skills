---
name: hermes-backup-restore
description: "Khôi phục backup Hermes: skills, memories, cron jobs."
---

# Khôi phục backup Hermes profile (máy mới)

**Trigger:** user gửi file backup `hermes_backup_YYYYMMDD.tar.gz` (hoặc .tar.gz chứa `.hermes/`) để khôi phục profile sang máy mới. Đã chạy thành công 2026-08: Termux/Android → Windows (70 → 115 skills).

## Quy trình

### 0. Xem trước, đừng vội
```bash
tar -tzf /c/Users/.../hermes_backup_YYYYMMDD.tar.gz | grep -v "cron/output" | head -60
```
- Backup thường chứa cả `.hermes/` (skills/, memories/, cron/jobs.json, config.yaml, auth.json, .env...).
- Hỏi user phạm vi: skills? memories? cron? Không bao giờ tự ý đè config/auth.

### 1. Giải nén vào temp (Windows path, KHÔNG /tmp)
```bash
TMP="$HOME/AppData/Local/Temp/backup_restore"; mkdir -p "$TMP"
tar -xzf "$SRC" -C "$TMP"
```
- Dùng `$HOME/AppData/Local/Temp` — native python/cmd không đọc được MSYS `/tmp`.

### 2. Restore skills
```bash
BK="$TMP/.hermes/skills"; SK="$HOME/AppData/Local/hermes/skills"
cd "$BK" && find . -mindepth 1 -maxdepth 1 ! -name '.*' \
  ! -name 'computer-use' ! -name 'dogfood' ! -name '*.skill' ! -name '*.md' \
  -exec cp -r {} "$SK/" \;
```
Loại trừ:
- **Dotfiles/runtime**: `.bundled_manifest`, `.curator_state`, `.usage.json*`, `.curator_backups`, `.archive` — là state của cài hiện tại, không đè.
- **File thừa**: `.skill` (zip export cũ), `.md` rời ở root skills.
- **Skill trùng vị trí cũ**: `computer-use/`, `dogfood/` ở top-level khi bản cài mới đã có tại `autonomous-ai-agents/computer-use`, `software-development/dogfood` — tránh trùng tên skill làm rối loader.
- Ưu tiên bản backup đè bản cũ (data user, backup mới hơn).

Verify: `find "$SK" -name SKILL.md | wc -l` (70 → 115 trong lần thực tế).

### 3. Restore memories (gộp + vừa budget)
- Đọc backup `MEMORY.md`/`USER.md`, gộp với bản hiện tại, dedupe, lược bỏ chi tiết máy cũ (vd path Termux) và entry trùng.
- Budget: user ~1375 chars, memory ~2200 chars — vượt là bị reject.
- Làm MỘT batch `memory()` với operations (replace entry dài → ngắn + add entry mới) — batch atomic, check budget trên kết quả cuối, không phải từng op.
- Nếu viết file trực tiếp (write_file) để restore nguyên bản: lần dùng memory tool sau sẽ báo over-budget → consolidate ngay bằng 1 batch.

### 4. Restore cron jobs
- Đọc `cron/jobs.json` (python + path Windows), recreate từng job bằng `cronjob create` với prompt gốc (reminder-type giữ nguyên văn bản).
- Job tham chiếu path máy cũ (`/data/data/com.termux/...`) → tạo xong **PAUSE** (`cronjob pause`) và báo user — đừng để job fire rồi fail mỗi ngày.
- Luôn `cronjob list` trước khi remove để lấy đúng job_id.

### 5. KHÔNG đụng machine-specific
`config.yaml`, `.env`, `auth.json`, `SOUL.md`, `state.db`, `kanban.db`, platform pairing — đè sẽ phá credentials/gateway của cài mới.

## Pitfalls khi tạo/cập nhật skill (skill_manage)
- **Description ≤ 60 chars** — 1 câu, trigger trước, kết thúc bằng dấu chấm. Dài hơn → reject: `new skills must fit the 60-char system-prompt budget`.
- **Description chứa `: ` phải bọc ngoặc kép** — nếu không YAML parse fail: `mapping values are not allowed here`.
- Cả 2 lỗi từng gặp trong 1 phiên restore thực tế (309-char reject → 61-char reject → quên quote colon).

## Verification cuối
- skills: đếm SKILL.md trước/sau; cron: `cronjob list` (đúng số job, trạng thái enabled/paused); memories: đọc lại 2 file.
- Dọn temp: `cd "$HOME" && rm -rf "$TMP"` (xem skill windows-gitbash-terminal nếu bị "Device or resource busy").
