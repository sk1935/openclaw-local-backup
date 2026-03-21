---
name: x-profile-analyzer
description: Analyze an X (Twitter) account profile from recent tweets (up to ~300 via Nitter+Camofox), output topic/style/interaction insights. Use when user asks for account profile analysis, persona breakdown, content style analysis, or audience/positioning insights for an X username.
---

# X Profile Analyzer

## Quick Run

```bash
# 推荐：100 条，速度和质量平衡
python3 scripts/x_profile_analyzer.py --user <username> --count 100

# 快速版：50 条
python3 scripts/x_profile_analyzer.py --user <username> --count 50

# 深度版：默认 300 条（Nitter 上限）
python3 scripts/x_profile_analyzer.py --user <username>
```

## Useful Flags

```bash
--json        # JSON 输出
--verbose     # 显示抓取进度
--no-analyze  # 只抓推文，不做 AI 分析
--port 9377   # Camofox 端口
--nitter ...  # 自定义 Nitter 实例
```

## Preconditions

1. Ensure Camofox is running on `localhost:9377` (or pass `--port`).
2. Keep network stable (Nitter波动会影响速度和成功率)。
3. For AI analysis mode, ensure one provider is available (MiniMax/OpenAI-compatible).

## Output Guidance

- First return key positioning in 1-3 lines.
- Then summarize:
  - 核心话题结构
  - 写作风格与语气
  - 互动模式与活跃节奏
  - 可执行建议（内容策略/增长切入点）
- If data quality is low (<30 tweets), explicitly lower confidence.

## Failure Handling

- If Nitter fetch fails: retry once with another `--nitter` host.
- If AI unavailable: rerun with `--no-analyze`, then do manual analysis from fetched tweets.
