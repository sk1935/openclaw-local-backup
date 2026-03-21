#!/usr/bin/env bash
set -euo pipefail

# 只给 opencli codex 这次调用注入 CDP endpoint，避免污染其它 opencli 命令。
# 用法：
#   source ./scripts/codex-opencli/env-codex-opencli.sh
#   opencli-codex status
#   opencli-codex read

OPENCLI_BIN_DEFAULT="/Users/ka/.npm-global/bin/opencli"
export OPENCLI_CODEX_CDP_ENDPOINT="${OPENCLI_CODEX_CDP_ENDPOINT:-http://127.0.0.1:9222}"
export OPENCLI_CODEX_ONLY_ENDPOINT="${OPENCLI_CODEX_ONLY_ENDPOINT:-$OPENCLI_CODEX_CDP_ENDPOINT}"
export OPENCLI_BIN="${OPENCLI_BIN:-$OPENCLI_BIN_DEFAULT}"

opencli-codex() {
  OPENCLI_CDP_ENDPOINT="$OPENCLI_CODEX_ONLY_ENDPOINT" \
  OPENCLI_CDP_TARGET=codex \
  "$OPENCLI_BIN" codex "$@"
}

export -f opencli-codex
