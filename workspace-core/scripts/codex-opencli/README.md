# codex-opencli 临时绕过

opencli 1.1.0 这里有个很直接的 bug：

- 文档写的是 `OPENCLI_CODEX_CDP_ENDPOINT`
- 实现实际只读 `OPENCLI_CDP_ENDPOINT`
- 所以 `opencli codex status` 在只设置 `OPENCLI_CODEX_CDP_ENDPOINT` 时，不会走 Codex 的 CDP，而是回退到默认 BrowserBridge，结果就可能读到你当前活跃的 X/Chrome 标签页

## 证据文件

源码位置：

- `/Users/ka/.npm-global/lib/node_modules/@jackwener/opencli/src/browser/cdp.ts`
- `/Users/ka/.npm-global/lib/node_modules/@jackwener/opencli/src/cli.ts`
- `/Users/ka/.npm-global/lib/node_modules/@jackwener/opencli/src/clis/codex/README.zh-CN.md`

关键逻辑：

```ts
// src/browser/cdp.ts
const endpoint = process.env.OPENCLI_CDP_ENDPOINT;
if (!endpoint) throw new Error('OPENCLI_CDP_ENDPOINT is not set');
```

```ts
// src/cli.ts
const BrowserFactory = process.env.OPENCLI_CDP_ENDPOINT ? CDPBridge : BrowserBridge;
```

文档却写：

```bash
export OPENCLI_CODEX_CDP_ENDPOINT="http://127.0.0.1:9222"
```

这俩根本没接上。

## 最短可用修法

### 方案 A：单次命令强制指定 Codex 9222

```bash
OPENCLI_CDP_ENDPOINT=http://127.0.0.1:9222 OPENCLI_CDP_TARGET=codex /Users/ka/.npm-global/bin/opencli codex status
OPENCLI_CDP_ENDPOINT=http://127.0.0.1:9222 OPENCLI_CDP_TARGET=codex /Users/ka/.npm-global/bin/opencli codex read
```

这是现在最稳的。

### 方案 B：只给 codex 包一层，不污染别的 opencli

```bash
source /Users/ka/.openclaw/workspace/scripts/codex-opencli/env-codex-opencli.sh
opencli-codex status
opencli-codex read
```

这个 wrapper 只在 `opencli-codex` 里注入：

- `OPENCLI_CDP_ENDPOINT=http://127.0.0.1:9222`
- `OPENCLI_CDP_TARGET=codex`

不会改 `~/.zshrc`。

## 如何验证

### 1) 先确认 Codex 9222 正常

```bash
curl http://127.0.0.1:9222/json/version
curl http://127.0.0.1:9222/json
```

理想情况下能看到：

- `User-Agent` 里有 `Codex/... Electron/...`
- `/json` 里有 `title: "Codex"`
- `url: "app://-/index.html?hostId=local"`

### 2) 复现 bug

```bash
OPENCLI_CODEX_CDP_ENDPOINT=http://127.0.0.1:9222 /Users/ka/.npm-global/bin/opencli codex status
```

如果输出 URL 是 X 页面，而不是 `app://-/index.html?hostId=local`，就说明它没读 `OPENCLI_CODEX_CDP_ENDPOINT`。

### 3) 验证绕过已生效

```bash
OPENCLI_CDP_ENDPOINT=http://127.0.0.1:9222 OPENCLI_CDP_TARGET=codex /Users/ka/.npm-global/bin/opencli codex status
OPENCLI_CDP_ENDPOINT=http://127.0.0.1:9222 OPENCLI_CDP_TARGET=codex /Users/ka/.npm-global/bin/opencli codex read
```

正确输出应类似：

- `status` => `Url = app://-/index.html?hostId=local`, `Title = Codex`
- `read` => 能读到 Codex 线程内容，而不是浏览器网页文本

## 一键诊断

```bash
bash /Users/ka/.openclaw/workspace/scripts/codex-opencli/diagnose-codex-opencli.sh
```

## 最小补丁思路（先别动全局包）

opencli 内部最小修法有两种。

### 补丁思路 1：codex 命令入口优先映射专用 env

在 codex 命令执行前加：

```ts
if (!process.env.OPENCLI_CDP_ENDPOINT && process.env.OPENCLI_CODEX_CDP_ENDPOINT) {
  process.env.OPENCLI_CDP_ENDPOINT = process.env.OPENCLI_CODEX_CDP_ENDPOINT;
}
if (!process.env.OPENCLI_CDP_TARGET) {
  process.env.OPENCLI_CDP_TARGET = 'codex';
}
```

优点：改动最小，直接修复文档和实现不一致。

### 补丁思路 2：CDPBridge.connect() 支持 site-specific env fallback

```ts
const endpoint = process.env.OPENCLI_CDP_ENDPOINT
  || process.env.OPENCLI_CODEX_CDP_ENDPOINT;
```

但这个还不够，因为 `src/cli.ts` 现在决定是否用 `CDPBridge` 也是看 `OPENCLI_CDP_ENDPOINT`。所以只改 `cdp.ts` 不够，`cli.ts` 也得一起补。

## 我更建议

别等上游修。现在先用 wrapper，最省事。
