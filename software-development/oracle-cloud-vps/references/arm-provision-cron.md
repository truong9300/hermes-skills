# ARM Provision Cron Setup

## On the VPS (runs every 10 min)
```bash
# Python script using OCI SDK
# Log: ~/arm-provision.log
# Success output: ~/arm-info.json (JSON with IP, instance ID, shape)

# Crontab entry (added via `crontab -e`)
*/10 * * * * cd /home/opc && /home/opc/hermes-env/bin/python /home/opc/arm-provision.py >> /home/opc/arm-provision.log 2>&1
```

## On Termux (checks every hour)
```bash
# Shell script that SSHes into VPS and checks arm-info.json
# If found, delivers notification via Telegram
# Cron: `cronjob create --no_agent --script check-arm.sh --schedule "0 * * * *"`
```

## Sample `check-arm.sh`
```bash
#!/data/data/com.termux/files/usr/bin/bash
RESULT=$(ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  -i ~/.ssh/oracle-osaka opc@VPS_IP \
  "cat ~/arm-info.json 2>/dev/null || echo 'NOT_FOUND'")
if [ "$RESULT" != "NOT_FOUND" ]; then
  echo "✅ ARM INSTANCE CREATED!"
  echo "$RESULT"
fi
```
