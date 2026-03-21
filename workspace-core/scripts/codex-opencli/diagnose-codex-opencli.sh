#!/usr/bin/env bash
set -euo pipefail

OPENCLI_BIN="${OPENCLI_BIN:-/Users/ka/.npm-global/bin/opencli}"
CODEX_ENDPOINT="${OPENCLI_CODEX_CDP_ENDPOINT:-http://127.0.0.1:9222}"
GLOBAL_ENDPOINT="${OPENCLI_CDP_ENDPOINT:-}"

say() { printf '\n== %s ==\n' "$*"; }

say "opencli version"
node -p "require('/Users/ka/.npm-global/lib/node_modules/@jackwener/opencli/package.json').version"

say "env"
printf 'OPENCLI_CODEX_CDP_ENDPOINT=%s\n' "$CODEX_ENDPOINT"
printf 'OPENCLI_CDP_ENDPOINT=%s\n' "${GLOBAL_ENDPOINT:-<empty>}"

say "grep implementation"
grep -RInE 'OPENCLI_CODEX_CDP_ENDPOINT|OPENCLI_CDP_ENDPOINT|connect\(|BrowserFactory|CDPBridge' \
  /Users/ka/.npm-global/lib/node_modules/@jackwener/opencli/src \
  /Users/ka/.npm-global/lib/node_modules/@jackwener/opencli/dist \
  --exclude-dir=node_modules | sed -n '1,80p'

say "curl codex cdp"
curl -s "$CODEX_ENDPOINT/json/version" | python3 -m json.tool || true
curl -s "$CODEX_ENDPOINT/json" | python3 -m json.tool | sed -n '1,80p' || true

say "repro: only OPENCLI_CODEX_CDP_ENDPOINT"
OPENCLI_CODEX_CDP_ENDPOINT="$CODEX_ENDPOINT" "$OPENCLI_BIN" codex status || true

say "control: force OPENCLI_CDP_ENDPOINT + target=codex"
OPENCLI_CDP_ENDPOINT="$CODEX_ENDPOINT" OPENCLI_CDP_TARGET=codex "$OPENCLI_BIN" codex status || true

say "control: force read"
OPENCLI_CDP_ENDPOINT="$CODEX_ENDPOINT" OPENCLI_CDP_TARGET=codex "$OPENCLI_BIN" codex read | sed -n '1,80p' || true
