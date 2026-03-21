Antigravity + opencli 最小接入方案

现在统一到本机最新且可用的 opencli：
- Antigravity.app：`/Applications/Antigravity.app`
- opencli：`/Users/ka/.npm-global/bin/opencli`
- opencli 版本：`1.1.0`
- CDP 端口：`http://127.0.0.1:9224`

平时怎么启动：
- 一把梭：
  - `bash /Users/ka/.openclaw/workspace/scripts/antigravity/bootstrap-antigravity-opencli.sh`
- 分步：
  - `bash /Users/ka/.openclaw/workspace/scripts/antigravity/start-antigravity-cdp.sh`
  - `source /Users/ka/.openclaw/workspace/scripts/antigravity/env-antigravity-opencli.sh`
  - `bash /Users/ka/.openclaw/workspace/scripts/antigravity/test-antigravity-opencli.sh`

各脚本作用：
- `start-antigravity-cdp.sh`
  - 尽量退出旧 Antigravity 进程
  - 用 `--remote-debugging-port=9224` 启动
  - 等待 CDP 端口就绪并输出状态
- `env-antigravity-opencli.sh`
  - 固定导出 `OPENCLI_CDP_ENDPOINT`
  - 固定导出 `OPENCLI_CDP_TARGET`
  - 固定导出 `OPENCLI_BIN=/Users/ka/.npm-global/bin/opencli`
- `test-antigravity-opencli.sh`
  - 先检查 CDP 是否活着
  - 再执行 `opencli antigravity status`
  - 再尝试 `opencli antigravity read`
- `bootstrap-antigravity-opencli.sh`
  - 启动 + 提示 source env + 自检

为什么选它：
- `/Users/ka/.npm-global/bin/opencli` = `1.1.0`，`opencli list` 明确包含 `antigravity`
- `/Users/ka/.npm-global.bak.20260317223237/bin/opencli` = `0.7.10`，`opencli list` 不包含 `antigravity`

限制仍然有：
- 没改 `~/.zshrc`
- 没动 launchd
- 没删旧版本，只是把 Antigravity 脚本收敛到这一个绝对路径
- 开新终端后，如果不用 bootstrap，仍要先 `source env-antigravity-opencli.sh`
