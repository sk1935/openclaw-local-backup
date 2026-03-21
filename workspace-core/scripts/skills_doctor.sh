#!/usr/bin/env bash
set -euo pipefail

WORKSPACE="/Users/ka/.openclaw/workspace"
SKILLS_DIR="$WORKSPACE/skills"
REPORT_DIR="$WORKSPACE/reports"
OUT="$REPORT_DIR/skills-doctor-$(date +%F).md"

mkdir -p "$REPORT_DIR"

echo "# Skills Doctor Report ($(date '+%F %T'))" > "$OUT"
echo >> "$OUT"

total=0
ok=0
warn=0
fail=0

check_repo() {
  local dir="$1"
  local name="$2"
  total=$((total+1))

  if [[ ! -f "$dir/SKILL.md" ]]; then
    fail=$((fail+1))
    echo "- ❌ $name: missing SKILL.md" >> "$OUT"
    return
  fi

  local repo_dir
  repo_dir=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null || true)

  if [[ -n "$repo_dir" ]]; then
    local branch commit remote dirty upstream
    branch=$(git -C "$repo_dir" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "?")
    commit=$(git -C "$repo_dir" rev-parse --short HEAD 2>/dev/null || echo "?")
    remote=$(git -C "$repo_dir" remote get-url origin 2>/dev/null || echo "none")
    dirty=$(git -C "$repo_dir" status --porcelain 2>/dev/null | wc -l | tr -d ' ')

    if git -C "$repo_dir" rev-parse --abbrev-ref --symbolic-full-name '@{u}' >/dev/null 2>&1; then
      upstream=$(git -C "$repo_dir" rev-list --left-right --count HEAD...@{u} 2>/dev/null || echo "0\t0")
    else
      upstream="n/a"
    fi

    if [[ "$dirty" != "0" ]]; then
      warn=$((warn+1))
      echo "- ⚠️ $name: dirty=$dirty branch=$branch commit=$commit upstream=$upstream remote=$remote repo=$(basename "$repo_dir")" >> "$OUT"
    else
      ok=$((ok+1))
      echo "- ✅ $name: clean branch=$branch commit=$commit upstream=$upstream remote=$remote repo=$(basename "$repo_dir")" >> "$OUT"
    fi
  else
    warn=$((warn+1))
    echo "- ⚠️ $name: no git repo" >> "$OUT"
  fi
}

while IFS= read -r skill_file; do
  [[ -z "$skill_file" ]] && continue
  d=$(dirname "$skill_file")
  name=$(basename "$d")
  check_repo "$d" "$name"
done < <(find -L "$SKILLS_DIR" -type f -name SKILL.md -not -path '*/_disabled/*')

echo >> "$OUT"
echo "## Summary" >> "$OUT"
echo "- total: $total" >> "$OUT"
echo "- ok: $ok" >> "$OUT"
echo "- warn: $warn" >> "$OUT"
echo "- fail: $fail" >> "$OUT"

echo "skills_doctor => total=$total ok=$ok warn=$warn fail=$fail"
echo "report: $OUT"
