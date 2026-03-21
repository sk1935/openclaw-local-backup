#!/usr/bin/env bash
set -euo pipefail
/usr/bin/python3 /Users/ka/.openclaw/workspace/scripts/daily_review.py >> /Users/ka/.openclaw/workspace/logs/cron-daily-review.log 2>&1
