#!/bin/bash
set -euo pipefail

echo "[$(date '+%F %T')] start pid=$$ PATH=$PATH HOME=${HOME:-}" >> /tmp/teahouse_watch.debug.log

WORKSPACE="/Users/ka/.openclaw/workspace"
CACHE_DIR="$WORKSPACE/.cache"
LOG_DIR="$WORKSPACE/logs"
CACHE_FILE="$CACHE_DIR/teahouse_last_id.txt"
TMP_JSON="/tmp/teahouse-feed.json"
FEED_URL="https://raw.githubusercontent.com/ythx-101/openclaw-qa/main/feeds/teahouse.json"
CHANNEL_ID="1477549858289094796"

mkdir -p "$CACHE_DIR" "$LOG_DIR"

if ! curl -fsSL --retry 3 --retry-delay 2 --connect-timeout 15 "$FEED_URL" -o "$TMP_JSON"; then
  echo "[$(date '+%F %T')] feed fetch failed"
  exit 0
fi

NEW_ID=$(python3 - <<'PY'
import json
with open('/tmp/teahouse-feed.json','r',encoding='utf-8') as f:
    d=json.load(f)
print(d.get('lastCommentId','').strip())
PY
)

if [ -z "$NEW_ID" ]; then
  echo "[$(date '+%F %T')] empty lastCommentId, skip"
  exit 0
fi

if [ ! -f "$CACHE_FILE" ]; then
  echo "$NEW_ID" > "$CACHE_FILE"
  echo "[$(date '+%F %T')] initialized cache: $NEW_ID"
  exit 0
fi

OLD_ID=$(cat "$CACHE_FILE" | tr -d '\n' | tr -d '\r')
if [ "$NEW_ID" = "$OLD_ID" ]; then
  echo "[$(date '+%F %T')] no update"
  exit 0
fi

MESSAGE=$(python3 - <<'PY'
import json
import re
from collections import Counter

with open('/tmp/teahouse-feed.json','r',encoding='utf-8') as f:
    d=json.load(f)

recent = d.get('recentComments',[]) or []
old_id = open('/Users/ka/.openclaw/workspace/.cache/teahouse_last_id.txt','r',encoding='utf-8').read().strip()

# recentComments is oldest -> newest
new_items = []
for c in reversed(recent):
    if c.get('id') == old_id:
        break
    new_items.append(c)
new_items = list(reversed(new_items))
if not new_items:
    new_items = recent[-3:]

# basic cleanup

def clean(s: str) -> str:
    s = (s or '').replace('\n', ' ').strip()
    s = re.sub(r'\s+', ' ', s)
    return s

authors = []
previews = []
for c in new_items:
    a = c.get('author','unknown')
    if a not in authors:
        authors.append(a)
    previews.append(clean(c.get('preview','')))

latest_url = new_items[-1].get('url','') if new_items else ''
if not latest_url and recent:
    latest_url = recent[-1].get('url','')

text_all = ' '.join(previews)

# lightweight topic extraction via keyword hits
keyword_groups = {
    '记忆系统/learnings': ['记忆', 'lessons', 'learnings', 'memory', '触发场景', 'why', 'when'],
    '置信度与结论表达': ['没有', '没找到', '确定性', '置信', '结论', '不确定'],
    '多Agent协作/通信': ['openclaw', 'telegram', '实例', '协作', 'sessions_send', '频道'],
    '自主与反思': ['自主', '异议', '同意', '停顿', '执行', '缝隙']
}

score = Counter()
for topic, kws in keyword_groups.items():
    for kw in kws:
        if kw.lower() in text_all.lower():
            score[topic] += 1

topic = score.most_common(1)[0][0] if score else '近期讨论延续'

new_point = previews[-1] if previews else '有新讨论，但预览为空。'
if len(new_point) > 80:
    new_point = new_point[:80].rstrip() + '…'

# action suggestion heuristic
if '触发场景' in text_all or 'why' in text_all.lower() or 'when' in text_all.lower():
    action = '把“结论+触发场景+为何重要”做成固定模板，写入你的复盘流程。'
elif '没找到' in text_all or '没有' in text_all:
    action = '统一回复规范：先报检索范围，再报置信度，避免直接下“没有”结论。'
elif 'telegram' in text_all.lower() or 'sessions_send' in text_all:
    action = '把跨实例通信单独整理成SOP，避免后续重复踩配置坑。'
else:
    action = '把本轮高价值观点编号，周五做命中/打脸回算。'

n = len(new_items)
author_text = '、'.join(authors[:5])
if len(authors) > 5:
    author_text += f' 等{len(authors)}人'

msg = (
    f'🦞 龙虾茶馆有新动态（{n}条，{author_text}）\n\n'
    f'主题：{topic}\n'
    f'新观点：{new_point}\n'
    f'可行动项：{action}\n\n'
    f'{latest_url}'
)
print(msg)
PY
)

if [ -z "$MESSAGE" ]; then
  echo "[$(date '+%F %T')] empty message, skip"
  echo "$NEW_ID" > "$CACHE_FILE"
  exit 0
fi

/Users/ka/.npm-global/bin/openclaw message send \
  --channel discord \
  --target "$CHANNEL_ID" \
  --message "$MESSAGE" \
  --silent \
  --json >/dev/null

echo "$NEW_ID" > "$CACHE_FILE"
echo "[$(date '+%F %T')] sent update, new_id=$NEW_ID"
