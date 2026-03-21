#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/env-antigravity-opencli.sh"

if [[ -z "${OPENCLI_BIN:-}" ]]; then
  echo "[error] 没找到 opencli，可先手动安装或把它加到 PATH" >&2
  exit 1
fi

echo "[info] OPENCLI_BIN=$OPENCLI_BIN"
echo "[info] OPENCLI_CDP_ENDPOINT=$OPENCLI_CDP_ENDPOINT"
echo "[info] OPENCLI_CDP_TARGET=$OPENCLI_CDP_TARGET"

echo "[step] 检查 CDP 端口"
curl -sf "$OPENCLI_CDP_ENDPOINT/json/version" | sed -n '1,20p'

echo "[step] 尝试 opencli antigravity status"
if "$OPENCLI_BIN" antigravity status; then
  echo "[ok] status 成功"
else
  echo "[error] antigravity status 失败" >&2
  exit 1
fi

echo "[step] 尝试 read（只读，不 send）"
if "$OPENCLI_BIN" antigravity read; then
  echo "[ok] read 成功"
else
  echo "[warn] antigravity read 失败；status 已通过，先保留为非阻塞项"
fi
