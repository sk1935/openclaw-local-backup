#!/usr/bin/env bash
set -euo pipefail

APP_PATH="${ANTIGRAVITY_APP_PATH:-/Applications/Antigravity.app}"
PORT="${ANTIGRAVITY_REMOTE_DEBUGGING_PORT:-9224}"
APP_BIN="$APP_PATH/Contents/MacOS/Electron"

if [[ ! -d "$APP_PATH" ]]; then
  echo "[error] 未找到 Antigravity.app: $APP_PATH" >&2
  exit 1
fi

if [[ ! -x "$APP_BIN" ]]; then
  echo "[error] 未找到可执行文件: $APP_BIN" >&2
  exit 1
fi

if pgrep -if "/Applications/Antigravity.app/Contents/MacOS/Electron" >/dev/null 2>&1; then
  echo "[info] 检测到已有 Antigravity 进程，先尽量退出"
  osascript -e 'tell application "Antigravity" to quit' >/dev/null 2>&1 || true
  sleep 2
fi

if pgrep -if "/Applications/Antigravity.app/Contents/MacOS/Electron" >/dev/null 2>&1; then
  echo "[info] 仍有残留进程，忽略并继续尝试重启"
  pkill -if "/Applications/Antigravity.app/Contents/MacOS/Electron" >/dev/null 2>&1 || true
  sleep 2
fi

echo "[info] 启动 Antigravity，remote debugging port=$PORT"
open -n -a "$APP_PATH" --args --remote-debugging-port="$PORT" >/dev/null 2>&1 || {
  echo "[error] open 启动失败" >&2
  exit 1
}

READY=0
for _ in {1..30}; do
  if curl -sf "http://127.0.0.1:${PORT}/json/version" >/tmp/antigravity-cdp-version.json 2>/dev/null; then
    READY=1
    break
  fi
  sleep 1
done

if [[ "$READY" != "1" ]]; then
  echo "[error] 等待 CDP 端口超时: http://127.0.0.1:${PORT}" >&2
  exit 1
fi

echo "[ok] Antigravity CDP 已就绪"
echo "[info] 端点: http://127.0.0.1:${PORT}"
echo "[info] 当前版本信息:"
cat /tmp/antigravity-cdp-version.json
