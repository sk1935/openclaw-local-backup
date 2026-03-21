# Claw Compactor Safe

This is a minimal, low-risk integration of `claw-compactor` for the local OpenClaw setup on this machine.

## What it does

- Runs a **read-only benchmark** against staged copies of:
  - workspace root `*.md`
  - `workspace/memory/*.md`
- Writes an optional JSON report
- Leaves live OpenClaw files untouched

## What it does not do

- Does **not** modify `~/.openclaw/agents/main/sessions/*.jsonl`
- Does **not** modify `~/.openclaw/agents/main/sessions/sessions.json`
- Does **not** modify `~/.openclaw/workspace/memory/*.md`
- Does **not** hook into every LLM request
- Does **not** enable Engram auto-ingestion or proxy mode

Those paths are intentionally out of scope because this machine already uses OpenClaw compaction, memory search, mem0, and isolated cron sessions.

## Commands

Run the safe benchmark:

```bash
/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/benchmark-openclaw
```

Print full JSON:

```bash
/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/benchmark-openclaw --json
```

Write to a custom report path:

```bash
/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/benchmark-openclaw \
  --write-report /Users/ka/.openclaw/workspace/reports/claw-compactor-safe-benchmark.json
```

Disable report writing:

```bash
/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/benchmark-openclaw --write-report ''
```

## Layout

- Wrapper: [run_safe.py](/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/run_safe.py)
- Shortcut: [benchmark-openclaw](/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/benchmark-openclaw)
- Vendor source: [claw-compactor-src](/Users/ka/.openclaw/workspace/scripts/claw-compactor-safe/vendor/claw-compactor-src)
