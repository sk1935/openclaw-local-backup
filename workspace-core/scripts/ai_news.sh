#!/bin/bash
set -euo pipefail

WORKSPACE="/Users/ka/.openclaw/workspace"
SKILL_DIR="$WORKSPACE/skills/tech-news-digest"
OUT_JSON="/tmp/td-merged.json"
MSG_FILE="/tmp/td-discord-message.txt"
ARCHIVE_DIR="$WORKSPACE/archive/tech-news-digest"
LOG_DIR="$WORKSPACE/logs"
CHANNEL_ID="1477549858289094796"

mkdir -p "$ARCHIVE_DIR" "$LOG_DIR" "$WORKSPACE/scripts"

cd "$SKILL_DIR"

python3 scripts/run-pipeline.py \
  --defaults config/defaults \
  --hours 48 \
  --freshness pd \
  --archive-dir "$ARCHIVE_DIR" \
  --output "$OUT_JSON" \
  --verbose --force

python3 - <<'PY' > "$MSG_FILE"
import json
from datetime import datetime
from pathlib import Path

out = Path('/tmp/td-merged.json')
if not out.exists():
    raise SystemExit('merged json missing')

data = json.loads(out.read_text())
topics = data.get('topics', {}) or {}

lines = []
lines.append(f"茶馆日报 | {datetime.now().strftime('%Y-%m-%d')}")
lines.append('')

max_topics = 4
max_items_per_topic = 3

# Sort by topic article count desc
items = []
for topic_id, topic_data in topics.items():
    articles = topic_data.get('articles', []) if isinstance(topic_data, dict) else []
    if not isinstance(articles, list) or not articles:
        continue
    items.append((topic_id, articles))

items.sort(key=lambda x: len(x[1]), reverse=True)

for topic_id, articles in items[:max_topics]:
    lines.append(f"【{topic_id}】")
    sorted_articles = sorted(
        [a for a in articles if isinstance(a, dict)],
        key=lambda a: a.get('quality_score', 0),
        reverse=True,
    )
    n = 0
    for a in sorted_articles:
        title = (a.get('title') or '').strip().replace('\n', ' ')
        if not title:
            continue
        link = a.get('link') or a.get('external_url') or a.get('reddit_url') or ''
        score = int(a.get('quality_score', 0) or 0)
        source = (a.get('source_name') or a.get('source_type') or 'source').strip()
        if link:
            lines.append(f"- {title} ({score}分, {source}) <{link}>")
        else:
            lines.append(f"- {title} ({score}分, {source})")
        n += 1
        if n >= max_items_per_topic:
            break
    lines.append('')

if len(lines) <= 2:
    lines.append('今天源数据太少，先发短版，晚点补充。')

msg = '\n'.join(lines).strip()
limit = 1850
if len(msg) > limit:
    msg = msg[:limit-20].rstrip() + '\n\n...（已截断）'
print(msg)
PY

MESSAGE_CONTENT=$(cat "$MSG_FILE")
if [ -z "$MESSAGE_CONTENT" ]; then
  echo "empty message, abort"
  exit 1
fi

openclaw message send \
  --channel discord \
  --target "$CHANNEL_ID" \
  --message "$MESSAGE_CONTENT" \
  --silent \
  --json
