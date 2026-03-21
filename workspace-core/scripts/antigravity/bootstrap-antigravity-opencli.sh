#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"$SCRIPT_DIR/start-antigravity-cdp.sh"

echo
echo "[next] 当前 shell 注入环境变量："
echo "  source $SCRIPT_DIR/env-antigravity-opencli.sh"
echo
echo "[step] 运行自检"
"$SCRIPT_DIR/test-antigravity-opencli.sh"
