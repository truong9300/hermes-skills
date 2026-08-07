# Cross-VPS ARM Check Pattern

When Hermes runs on a different machine (e.g. Termux) from the Oracle provisioning script, use a no_agent cron job that periodically SSHes in and checks for a marker file.

## Termux → VPS Oracle check

```
Termux (has Telegram)  ──SSH──→  VPS Osaka (runs arm-provision.py)
                │                          │
         Cron每 hour                  Cron每 10 min
         check-arm.sh                  arm-provision.py
         (~/arm-info.json)             (~/arm-info.json)
```

## Cron setup on Termux

1. Script: `~/.hermes/scripts/check-arm.sh`
```bash
#!/data/data/com.termux/files/usr/bin/bash
RESULT=$(ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -i /data/data/com.termux/files/home/.ssh/oracle-osaka \
  opc@VPS_IP "cat ~/arm-info.json 2>/dev/null || echo 'NOT_FOUND'")
if [ "$RESULT" != "NOT_FOUND" ]; then
  echo "✅ ARM INSTANCE CREATED!"
  echo "$RESULT"
  echo "SSH: ssh -i ~/.ssh/oracle-osaka opc@IP"
fi
```

2. Cron: `cronjob(action='create', no_agent=True, script='check-arm.sh', schedule='0 * * * *')`

When the VPS script succeeds (writes `arm-info.json`), the next cron tick on Termux detects it and delivers the info to Telegram.
