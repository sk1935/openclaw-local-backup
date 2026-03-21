# Skills 快速用法记录

更新时间：2026-03-07

## 可直接按 Skill 调用

- `bitget-wallet-skill/SKILL.md`
  - 代币行情、swap 报价、安全检查、K 线、排行榜。
- `browser-use-skill/SKILL.md`
  - Browser Use 自动化浏览器任务（登录后人工接管/继续自动化）。
- `grok-bridge/SKILL.md`
  - 桥接 Grok（CLI/API）能力到本地工作流，便于脚本化调用与流水线串联。
- `nblm/SKILL.md`
  - NotebookLM 查询与引用式问答，首次自动处理登录环境。
- `tech-news-digest/SKILL.md`
  - 多源新闻摘要 pipeline（RSS/X/GitHub/Reddit/Web）。
- `x-skills/x-collect|x-filter|x-create|x-publish/SKILL.md`
  - X 内容流水线拆分技能。
- `api-relay-audit/SKILL.md`
  - API 中转安全审计。
- `x-content-pipeline/SKILL.md`
  - X 内容标准化产出链路。
- `x-tweet-fetcher/SKILL.md`
  - 抓 tweet/reply/thread（基础+增强模式）。
- `zk-x-writer/SKILL.md`
  - 强制写作 skill（先读 4 文件再产出）。

## README 驱动（建议后续封装成 skill）

- `Agent-Reach/README.md`
  - 网络可达性诊断；重点命令 `agent-reach doctor`。
- `AI-Vibe-Writing-Skills/README.md`
  - 写作工作流与模板，偏方法库。
- `awesome-seedance-2-prompts/README.md`
  - 视频提示词素材库。
- `x-profile-analyzer/README.md`
  - X 账号画像分析（50/100/300 条）。

## 执行约定
- 任务开始先扫 skill，匹配就优先调用。
- 输出要带：skill 名 + 关键结果 + 下一步建议。
- 新增仓库先更新：`SKILLS_SOURCES.lock.md` + `SKILLS_USAGE.md`。
