---
name: windows-gitbash-terminal
description: "Windows git-bash: mở app, check process, MSYS path trap."
---

# Windows + git-bash terminal — patterns & pitfalls

**Trigger:** chạy terminal trên Windows host (Hermes dùng git-bash/MSYS), cần mở GUI app, kiểm tra process, hoặc xử lý path giữa bash và tool Windows native.

## Mở GUI app (Chrome, Explorer, app bất kỳ)
```bash
powershell -Command "Start-Process 'C:\Program Files\Google\Chrome\Application\chrome.exe'"
```
- Luôn dùng **full path tuyệt đối** tới exe.
- KHÔNG dùng `cmd //c start chrome` — MSYS làm hỏng `//` (thường mở cmd tương tác, không chạy lệnh, exit code vẫn 0).
- KHÔNG background bằng `&` trong terminal foreground (Hermes chặn) — `Start-Process` tự detach; process dài hạn thật sự thì dùng `terminal(background=true)`.

## Kiểm tra process
```bash
tasklist | grep -i chrome      # xem tiến trình
tasklist | grep -ci chrome     # đếm (grep không match → exit 1, không phải lỗi)
```
- KHÔNG dùng `tasklist //FI "IMAGENAME eq chrome.exe"` — `//` bị MSYS path-convert nên filter hỏng, trả về rỗng âm thầm.

## Path: bash (MSYS) vs native Windows
- Tool bash (tar, ls, cp, grep): dùng `/c/Users/BAO/...` hoặc `$HOME/...`.
- Tool native (python.exe, cmd): KHÔNG hiểu `/tmp` hay `/c/...` — phải truyền `C:\Users\BAO\...`.
- `tar` với tham số dạng `C:\...` bị lỗi `Cannot connect to C: resolve failed` — luôn dùng `/c/...`.
- MSYS `/tmp` là path ảo: native python không thấy `/tmp/foo`. Muốn chia sẻ file tạm giữa bash và native tool → giải nén vào `$HOME/AppData/Local/Temp/...` và truyền dạng Windows cho native.

## rm -rf "Device or resource busy"
- Xảy ra khi shell cwd đang nằm TRONG thư mục muốn xóa (cwd persist giữa các lần gọi terminal). Fix: `cd "$HOME"` trước rồi retry — lần sau thường sạch.

## Verification
- Sau khi mở app: `tasklist | grep -i <app>` thấy process = thành công. Đừng tin exit code của lệnh mở (cmd //c trả 0 kể cả khi không làm gì).
