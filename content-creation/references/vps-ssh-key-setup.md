# SSH Key Auth cho VPS LowendViet

## Setup (đã làm — July 2026)

```bash
# === Trên VPS (chạy 1 lần) ===
mkdir -p ~/.ssh && chmod 700 ~/.ssh
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N "" -q
cat ~/.ssh/id_ed25519.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys

# === Trên máy client (Termux) ===
# Copy private key từ VPS
cat ~/.ssh/id_ed25519   # lấy nội dung
# Lưu vào ~/.ssh/id_ed25519
chmod 600 ~/.ssh/id_ed25519

# SSH config:
echo "Host lowendviet
  HostName 180.93.139.26
  Port 22601
  User root
  IdentityFile ~/.ssh/id_ed25519
  StrictHostKeyChecking no" > ~/.ssh/config
chmod 600 ~/.ssh/config

# Test
ssh lowendviet "echo OK"
```

## Tắt password auth (tăng bảo mật)

```bash
ssh lowendviet "
sed -i 's/^PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
sed -i 's/^#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
systemctl restart sshd
"
```

## Copy key sang máy khác

```bash
# Trên máy cũ, in key ra:
cat ~/.ssh/id_ed25519

# Trên máy mới:
mkdir -p ~/.ssh && chmod 700 ~/.ssh
nano ~/.ssh/id_ed25519   # paste nội dung
chmod 600 ~/.ssh/id_ed25519
# Thêm SSH config như trên
```

## Lợi ích

- Không cần sshpass (pass không lộ trong script)
- Brute-force proof
- `scp file.txt lowendviet:/root/` — tiện cho transfer
