# Termux Disk Cleanup Guide

Termux's home and system partitions share the same Android data partition (`/dev/block/dm-8`), so **every package and every home file counts against the same 6.2–16GB pool** (device-dependent).

## Diagnostic Flow

```bash
# Quick overview
df -h /

# Home directory breakdown
du -sh ~/ 2>/dev/null | sort -rh | head -10

# System package breakdown (/usr/ is part of same partition)
du -sh /data/data/com.termux/files/usr/lib/*/ 2>/dev/null | sort -rh | head -15

# Total /usr/ size
du -sh /data/data/com.termux/files/usr/
```

## Biggest Cache Targets

| Item | Typical Size | Clean Command |
|------|-------------|---------------|
| npm cache | 2–3 GB | `npm cache clean --force` |
| pip cache | 200–600 MB | `pip cache purge` |
| npm npx cache | 200–400 MB | `rm -rf ~/.npm/_npx` |
| Cargo registry | 800–1000 MB | `rm -rf ~/.cargo/registry` |
| Hermes internal .git | 400–500 MB | `rm -rf ~/.hermes/hermes-agent/.git` |
| pip install temp dirs | 100–200 MB each | `rm -rf /data/data/com.termux/files/usr/tmp/pip-*` |
| node-gyp cache | 50–70 MB | `rm -rf ~/.cache/node-gyp` |
| old log files | 1–5 MB | `rm -f ~/*.log` |

## Heavy Installed Packages (in /usr/lib/)

These are **intentional** installs via `pkg install`. Only remove if the capability is not needed:

| Package | Size | Needed For |
|---------|------|------------|
| python3.13/site-packages | ~930 MB | Almost everything (Hermes, scripts) |
| chromium | ~575 MB | Browser automation via Selenium |
| rustlib | ~510 MB | Rust compilation only |
| node_modules | ~500 MB | Node.js development |

To remove a package: `pkg uninstall <name>`

## Large Project / Temp Directories

Check for these under `~/`:

```bash
find ~/ -maxdepth 1 -type d -size +50M 2>/dev/null | sort
```

Common cleanup targets:
- Old video frames: `~/8khoan_frames`, `~/6g_frames`, etc. (100–500 MB)
- Render projects: `~/youtube-niches`, `~/japan-channel`, `~/OpenMontage` (150 MB – 1 GB)
- Node.js projects: `~/giaobai` with `node_modules/` (300–500 MB)
- Temp dirs: `~/tmp`, `~/_tmp` (100–500 MB)

## Verify After Cleanup

```bash
sync && sleep 2 && df -h /
```

If `df` still shows 100% but `du -sh ~/` is under the partition size, the remaining space is used by `/data/data/com.termux/files/usr/` (system packages).
