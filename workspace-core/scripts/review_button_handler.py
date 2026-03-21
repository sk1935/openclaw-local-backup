#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import re
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Shanghai")
OPT_RE = re.compile(r"^OPTIMIZE_TASK:\s*(.+?)\s*$", re.MULTILINE)
AUTO_RE = re.compile(r"^AUTO_START_TASK:\s*(.+?)\s*$", re.MULTILINE)

BUTTON_MAP = {
    "要优化": 1,
    "明天再说": 2,
    "先不动": 0,
    # 兼容旧按钮
    "开始": 1,
    "顺延一天": 2,
    "跳过": 0,
}


def extract_task(text: str):
    m = OPT_RE.search(text or "")
    if m:
        return "OPTIMIZE_TASK", m.group(1).strip()
    m = AUTO_RE.search(text or "")
    if m:
        return "AUTO_START_TASK", m.group(1).strip()
    return None, None


def next_run_at(days_ahead: int, hour: int = 3, minute: int = 0):
    now = dt.datetime.now(TZ)
    target_date = (now + dt.timedelta(days=days_ahead)).date()
    return dt.datetime(target_date.year, target_date.month, target_date.day, hour, minute, tzinfo=TZ)


def build_plan(button: str, message_text: str):
    source_field, task = extract_task(message_text)
    if not task:
        return {
            "ok": False,
            "reason": "missing_task_marker",
            "message": "未找到 OPTIMIZE_TASK: 或 AUTO_START_TASK:",
        }

    if button not in BUTTON_MAP:
        return {
            "ok": False,
            "reason": "unknown_button",
            "message": f"未知按钮: {button}",
        }

    days = BUTTON_MAP[button]
    if days == 0:
        return {
            "ok": True,
            "action": "skip",
            "sourceField": source_field,
            "task": task,
            "button": button,
            "createCron": False,
        }

    at = next_run_at(days)
    reminder_text = f"提醒：现在开始处理这个优化项：{task}"
    return {
        "ok": True,
        "action": "schedule",
        "sourceField": source_field,
        "task": task,
        "button": button,
        "createCron": True,
        "schedule": {
            "kind": "at",
            "at": at.isoformat(),
        },
        "payload": {
            "kind": "systemEvent",
            "text": reminder_text,
        },
        "jobName": f"review-optimize::{task[:48]}",
        "taskKey": f"review-optimize::{task.lower()}",
    }


def main():
    ap = argparse.ArgumentParser(description="Parse review button click into a scheduling plan")
    ap.add_argument("--button", required=True, help="Button label clicked")
    ap.add_argument("--message-file", help="Path to source message text")
    ap.add_argument("--message-text", help="Inline source message text")
    args = ap.parse_args()

    if args.message_file:
        with open(args.message_file, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        text = args.message_text or ""

    plan = build_plan(args.button, text)
    print(json.dumps(plan, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
