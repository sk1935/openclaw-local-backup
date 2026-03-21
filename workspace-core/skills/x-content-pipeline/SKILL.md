---
name: x-content-pipeline
description: Standardized pipeline for X/Twitter content production with OpenClaw. Use when user asks to write X tweets/threads/articles and wants consistent workflow memory. Supports three modes: (1) AI/topic content via x-tweet-fetcher + x-collect + x-filter + x-create, (2) GitHub project sharing via gitingest + x-collect + x-filter + x-create, (3) hybrid mode combining social signals and repo evidence.
---

# X Content Pipeline (ka 标准链路)

## 固定目标
- 先证据，后观点。
- 先选题，后成稿。
- 输出直接可发版本（默认 A/B）。

## 模式选择
1. **AI 内容/热点测评**
   - 用 `x-tweet-fetcher` 抓中英讨论信号。
   - 再走 `x-collect -> x-filter -> x-create`。

2. **GitHub 项目分享**
   - 用 `gitingest` 先抽 repo digest（结构/关键模块/证据点）。
   - 再走 `x-collect -> x-filter -> x-create`。

3. **深度测评（社交+代码）**
   - 同时用 `x-tweet-fetcher + gitingest`。
   - 合并后走 `x-collect -> x-filter -> x-create`。

## 输出规范
- 默认输出：
  - 1 个主版本 + 1 个备选版本（A/B）
  - 明确主张 + 至少 2 个证据点 + 收尾互动问题
- 用户指定长度时，优先遵守：
  - 单条短推 / 线程（指定条数） / X Article 长文

## 风格约束（强制）
- 叠加 `zk-x-writer` 风格文件。
- 用 ka 风格：直给、非官腔、有判断、可执行。
- 禁止空话和模板腔。

## 透明说明（强制）
- 每次交付前，简要说明本次走的是哪条链路：
  - fetcher-only / full pipeline / hybrid。
- 若未完整走 collect/filter，必须明说。

## 默认口令（建议用户复用）
- “按标准链路写：先抓素材、再筛题、最后 A/B 出稿。”
- “按 GitHub 分享链路写：先 ingest repo，再出 X Article。”
- “按混合链路写：社交信号 + repo 证据，再成稿。”
