# LowendViet VPS (Việt Nam)

Provider: **LowendViet** (lowendviet.com / my.lowendviet.com)  
Location: TPHCM (Vietnam)  
Typical specs: 1 CPU, 2GB RAM, 20GB SSD, 1TB transfer  
Price: ~$6-7/month

## Connection Details

```yaml
ssh_port: 22601  # non-standard
user: root
default_os: Ubuntu 22.04 v2
```

## First Login — Password Expired

Ubuntu images may have an **expired root password** enforced by system policy. SSH rejects with:
```
You are required to change your password immediately (administrator enforced).
WARNING: Your password has expired.
Password change required but no TTY available.
```

**Fix:** Use `expect` to automate the password change:
```bash
pkg install expect  # on Termux

cat > changepass.exp << 'EXP'
#!/usr/bin/expect
set timeout 15
spawn sshpass -p "OLDPASS" ssh -p 22601 root@IP
expect "Current password:"
send "OLDPASS\r"
expect "New password:"
send "NEWPASS\r"
expect "Retype new password:"
send "NEWPASS\r"
expect eof
EXP

expect changepass.exp
```

Or — use the LowendViet control panel at **my.lowendviet.com** to reset the root password or add an SSH key before the first login attempt.

## apt — Force IPv4 + Vietnamese Mirror

The VPS may not have IPv6 working, causing apt to hang trying to reach `us.archive.ubuntu.com` IPv6 endpoints:
```
E: Failed to fetch http://us.archive.ubuntu.com/ubuntu/...
Cannot initiate the connection to us.archive.ubuntu.com:80 (2620:2d:4002:1::103).
 - connect (101: Network is unreachable)
```

**Fix — Force IPv4 AND switch to a Vietnamese mirror (xtom is fast from VN):**
```bash
# 1. Force IPv4 for apt
echo 'Acquire::ForceIPv4 "true";' > /etc/apt/apt.conf.d/99force-ipv4

# 2. Replace US archive with xtom Vietnamese mirror (much faster)
sed -i 's|http://us.archive.ubuntu.com/ubuntu|http://mirrors.xtom.com/ubuntu|g' /etc/apt/sources.list
sed -i 's|http://security.ubuntu.com/ubuntu|http://mirrors.xtom.com/ubuntu|g' /etc/apt/sources.list

# 3. Update
apt update
```

**Why both fixes are needed:** ForceIPv4 alone still talks to US servers with slow latency (~200ms). The xtom mirror in Singapore/VN reduces latency to ~30ms and is much faster for package downloads (ffmpeg install drops from ~2min to ~20s).

## VOX Pipeline Install (Tested Working July 2026)

This VPS provider is capable of running the full VOX explainer video pipeline. Tested with a 2GB RAM / 1 CPU instance:

```bash
# Full setup (5-10 minutes)
apt install -y ffmpeg python3.10-venv python3-pip
python3 -m venv /root/voxenv
source /root/voxenv/bin/activate
pip install openai edge-tts pillow cairocffi requests

# Download Bangers font for VOX titles
mkdir -p /usr/local/share/fonts
curl -sL 'https://github.com/google/fonts/raw/main/ofl/bangers/Bangers-Regular.ttf' \
  -o /usr/local/share/fonts/Bangers.ttf
fc-cache -f

# Verify
ffmpeg -version | head -1
python3 -c 'from edge_tts import Communicate; print("edge-tts OK")'
python3 -c 'import cairocffi; print("cairo OK")'
```

## Typical apt/Package Install Times

- `apt update`: ~20-40s (once IPv4 is forced)
- `ffmpeg`: ~30-60s
- `python3-pip + python3-venv`: ~15-30s
- Full VOX dev setup (ffmpeg + Cairo + Python deps): ~3-5 minutes

## Performance for VOX Rendering

| Metric | Value |
|--------|-------|
| RAM | 2GB (1.6GB free on fresh install) |
| Disk | 19GB (15GB free on fresh Ubuntu) |
| CPU | x86_64, single core |
| Swap | 500MB (Ubuntu default) |
| VOX render | ✅ Works. 720p scenes render in reasonable time |
