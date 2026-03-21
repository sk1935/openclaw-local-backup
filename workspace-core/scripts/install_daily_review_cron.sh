#!/usr/bin/env bash
set -euo pipefail
CRON_LINE="0 23 * * * /usr/bin/python3 /Users/ka/.openclaw/workspace/scripts/daily_review.py >> /Users/ka/.openclaw/workspace/logs/cron-daily-review.log 2>&1"
( crontab -l 2>/dev/null | grep -v 'daily_review.py' ; echo "$CRON_LINE" ) | crontab -
echo "installed: $CRON_LINE"
