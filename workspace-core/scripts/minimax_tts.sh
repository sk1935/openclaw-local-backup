#!/bin/zsh
SCRIPT_DIR=$(cd -- "$(dirname -- "$0")" && pwd)

if [[ $# -eq 0 ]]; then
  exec python3 "$SCRIPT_DIR/minimax_tts.py"
fi

if [[ "$1" == --* ]]; then
  exec python3 "$SCRIPT_DIR/minimax_tts.py" "$@"
fi

TEXT="$1"
shift
exec python3 "$SCRIPT_DIR/minimax_tts.py" --text "$TEXT" "$@"
