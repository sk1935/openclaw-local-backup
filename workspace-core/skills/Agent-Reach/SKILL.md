---
name: agent-reach
description: Install and diagnose Agent Reach connectivity on the local machine. Use when user asks to install Agent Reach, run network reachability checks, troubleshoot provider/tool access, or verify what endpoints are reachable.
---

# Agent Reach

## Quick Actions

```bash
# 安装（若未安装）
bash -lc "curl -fsSL https://raw.githubusercontent.com/Panniantong/agent-reach/main/docs/install.md"

# 诊断（最常用）
agent-reach doctor
```

## Typical Workflow

1. Run `agent-reach doctor`.
2. Parse failed checks (DNS/TLS/API/provider).
3. Return: root cause + fix command + expected result.

## Output Format (recommended)

- 结论（是否可用）
- 失败项（按优先级）
- 修复动作（可复制命令）
- 复检结果

## Notes

- Prefer `doctor` first before manual guesswork.
- If command missing, install first then rerun diagnostics.
