#!/usr/bin/env python3
import json
import os
from datetime import datetime, timezone
from pathlib import Path

STATUS_FILE = Path('/Users/ka/.openclaw/workspace/automation/state/monitor_status.json')

def update_status(task_name, status, error=None):
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if STATUS_FILE.exists():
        try:
            data = json.loads(STATUS_FILE.read_text())
        except:
            data = {}
    else:
        data = {}
    
    data[task_name] = {
        "status": status,
        "last_check": datetime.now(timezone.utc).isoformat(),
        "error": error
    }
    
    STATUS_FILE.write_text(json.dumps(data, indent=2))

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: monitor_status_guard.py <task_name> <status> [error]")
        sys.exit(1)
    
    task_name = sys.argv[1]
    status = sys.argv[2]
    error = sys.argv[3] if len(sys.argv) > 3 else None
    update_status(task_name, status, error)
