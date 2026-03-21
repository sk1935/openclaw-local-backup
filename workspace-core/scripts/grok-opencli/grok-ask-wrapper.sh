#!/usr/bin/env bash
set -uo pipefail

OPENCLI_BIN="${OPENCLI_BIN:-/Users/ka/.npm-global/bin/opencli}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
READ_SCRIPT="$SCRIPT_DIR/grok-read.mjs"
TIMEOUT_SEC="${GROK_ASK_TIMEOUT:-180}"
NEW_FLAG="${GROK_ASK_NEW:-false}"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 'your prompt'" >&2
  exit 2
fi

PROMPT="$*"
TMP_OUT="$(mktemp)"
TMP_ERR="$(mktemp)"
cleanup() {
  rm -f "$TMP_OUT" "$TMP_ERR"
}
trap cleanup EXIT

set +e
"$OPENCLI_BIN" grok ask --prompt "$PROMPT" --timeout "$TIMEOUT_SEC" --new "$NEW_FLAG" --format json >"$TMP_OUT" 2>"$TMP_ERR"
RC=$?
set -e

if [[ $RC -eq 0 ]]; then
  cat "$TMP_OUT"
  exit 0
fi

ERR_TEXT="$(cat "$TMP_ERR" 2>/dev/null || true)"
OUT_TEXT="$(cat "$TMP_OUT" 2>/dev/null || true)"

{
  echo "[grok-ask-wrapper] opencli grok ask exit=$RC" >&2
  if [[ -n "$ERR_TEXT" ]]; then
    echo "$ERR_TEXT" >&2
  fi
  if [[ -n "$OUT_TEXT" ]]; then
    echo "$OUT_TEXT" >&2
  fi
  echo "[grok-ask-wrapper] ask 失败；如果页面里其实已经发出去了，下面尝试只读当前 Grok 页最后回复..." >&2
} 

set +e
node "$READ_SCRIPT" >"$TMP_OUT" 2>"$TMP_ERR"
READ_RC=$?
set -e

if [[ $READ_RC -eq 0 ]]; then
  cat "$TMP_OUT"
  exit 10
fi

{
  echo "[grok-ask-wrapper] read 也失败了。" >&2
  cat "$TMP_ERR" >&2 || true
  echo "[grok-ask-wrapper] 这次至少能确认：发送链路和读回链路没有被同一个命令可靠覆盖。" >&2
} 

exit $RC
