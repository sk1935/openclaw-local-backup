# Skills 快速用法记录

更新时间：2026-03-07

## 一、可直接按 Skill 调用（优先）

### 1) bitget-wallet-skill
- 文档：`bitget-wallet-skill/SKILL.md`
- 用途：代币行情、Swap 报价、安全检测、K 线、排行榜。
- 注意：先看 SKILL.md 的 Amount 单位与链支持范围，避免把 human-readable 数值当 wei。

### 2) nblm
- 文档：`nblm/SKILL.md`
- 用途：查 Google NotebookLM，做带来源引用的问答。
- 用法：按 SKILL 里的 `/nblm <command>` 走；首次会自动处理环境与登录。

### 3) tech-news-digest
- 文档：`tech-news-digest/SKILL.md`
- 用途：多源技术新闻摘要（RSS/X/GitHub/Reddit/Web）。
- 关键：先配环境变量（如 `X_BEARER_TOKEN`/`BRAVE_API_KEY`/`GITHUB_TOKEN`），再跑 pipeline。

### 4) x-skills（子 skill 组合）
- 文档：
  - `x-skills/x-collect/SKILL.md`
  - `x-skills/x-filter/SKILL.md`
  - `x-skills/x-create/SKILL.md`
  - `x-skills/x-publish/SKILL.md`
- 用途：X 内容链路（采集→筛选→创作→发布）。

### 5) api-relay-audit
- 文档：`api-relay-audit/SKILL.md`
- 用途：API 中转站安全检测（证书、header、暴露面、风控）。

### 6) x-content-pipeline
- 文档：`x-content-pipeline/SKILL.md`
- 用途：X 内容标准化流水线（你当前写作/发布链路）。

### 7) x-tweet-fetcher
- 文档：`x-tweet-fetcher/SKILL.md`
- 用途：抓取 tweet/reply/thread，支持基础模式与增强模式。

### 8) zk-x-writer
- 文档：`zk-x-writer/SKILL.md`
- 用途：你的强制写作 skill，先读 4 文件再产出。

---

## 二、主要是项目仓库（README 驱动）

### 1) Agent-Reach
- 文档：`Agent-Reach/README.md`
- 用途：Agent 网络可达性诊断与安装辅助。
- 先看“快速上手”和 `agent-reach doctor`。

### 2) AI-Vibe-Writing-Skills
- 文档：`AI-Vibe-Writing-Skills/README.md`
- 用途：写作技能集合与模板结构。
- 建议：先按 README 的安装/目录规范接入，再映射到本地 skill。

### 3) awesome-seedance-2-prompts
- 文档：`awesome-seedance-2-prompts/README.md`
- 用途：视频提示词库（偏素材库，不是执行型 skill）。

### 4) x-profile-analyzer
- 文档：`x-profile-analyzer/README.md`
- 用途：X 账号画像分析（50/100/300 条模式）。
- 建议：后续封装成可一键调用的本地 skill。

---

## 三、统一操作约定（后续执行）
- 任务开始先扫可用 skill，匹配就优先调用。
- 调用后必须回报：用了哪个 skill、关键结果、下一步建议。
- 新增仓库先写入 `skills/sources.lock.md` + 本文件。
