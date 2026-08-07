#!/bin/bash
# Cron wrapper for Oracle ARM auto-provision script
# This wrapper exists because no_agent cron jobs resolve scripts
# relative to ~/.hermes/scripts/ and cannot pass arguments directly.
exec python3 /data/data/com.termux/files/home/.local/bin/oracle-arm-provision.py --cron
