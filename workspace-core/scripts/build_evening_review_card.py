#!/usr/bin/env python3
import argparse
import json
import sys
from typing import Optional

BUTTONS = ["要优化", "先不动", "明天再说"]


def clean(value: Optional[str]) -> str:
    return (value or "").strip()


def build_message(wins: str, mistake: str, tomorrow: str, task: str) -> str:
    parts = [
        f"今天最值钱：{clean(wins)}",
        f"今天最蠢：{clean(mistake)}",
        f"明天最该干：{clean(tomorrow)}",
        f"OPTIMIZE_TASK: {clean(task)}",
    ]
    return "\n".join(parts)


def build_payload(channel: str, wins: str, mistake: str, tomorrow: str, task: str) -> dict:
    message = build_message(wins, mistake, tomorrow, task)
    return {
        "channel": "discord",
        "action": "send",
        "target": channel,
        "message": message,
        "components": {
            "text": "选一个：",
            "reusable": True,
            "blocks": [
                {
                    "type": "actions",
                    "buttons": [{"label": label, "style": "secondary"} for label in BUTTONS],
                }
            ],
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build a stable Discord evening review card payload")
    ap.add_argument("--channel", default="1475632622842544168", help="Discord channel id")
    ap.add_argument("--wins", required=True, help="今天最值钱")
    ap.add_argument("--mistake", required=True, help="今天最蠢")
    ap.add_argument("--tomorrow", required=True, help="明天最该干")
    ap.add_argument("--task", required=True, help="OPTIMIZE_TASK 内容")
    args = ap.parse_args()

    required = {
        "wins": clean(args.wins),
        "mistake": clean(args.mistake),
        "tomorrow": clean(args.tomorrow),
        "task": clean(args.task),
    }
    missing = [k for k, v in required.items() if not v]
    if missing:
        print(json.dumps({"ok": False, "missing": missing}, ensure_ascii=False))
        return 1

    payload = build_payload(args.channel, required["wins"], required["mistake"], required["tomorrow"], required["task"])
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
