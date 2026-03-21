# grok-opencli 最小可用方案

现在能做的：
- `opencli grok ask` 基本能把消息发出去。
- 可以用这里的 wrapper 把调用姿势固定下来。
- 可以额外用 `grok-read.mjs` 去读当前 Grok 页面的最后回复，作为“发/读分离”的保守绕过。

现在做不到的：
- 不能保证 `opencli grok ask` 自己稳定读回结果。
- 不能确认 Grok 页面所有版本都能被 `grok-read.mjs` 命中；它只是 DOM 兜底读取，不是官方协议。
- 这里没有改全局 opencli 包，所以没有从根上修掉 ask 的实现缺陷。

最值得继续推进的一步：
- 直接给 opencli 补 `grok send` + `grok read` 两个命令，别再把“发送”和“等待读回”绑死在一个 `ask` 里。

## 证据

1. opencli 1.1.0 里，Grok 只有一个命令：
   - `opencli grok --help` 只显示 `ask`
   - 源码目录只有一个文件：`src/clis/grok/ask.ts`

2. `grok ask` 实现位置：
   - `@jackwener/opencli/src/clis/grok/ask.ts`

3. ask 的薄弱点很明显：
   - 发送阶段用的是很脆的 DOM 选择器：
     - 输入框只找 `textarea`
     - 提交按钮先写死 `button[aria-label="提交"]`，再兜底 `button[type="submit"]`
   - 读回复阶段只认：
     - `div.message-bubble`
     - `[data-testid="message-bubble"]`
   - 然后取最后一个 bubble 的 `innerText`
   - 如果页面真实 DOM 不是这套命名，或者最后一个 bubble 还是用户消息、流式节点、占位节点，就会一直轮询不到“稳定回复”

4. ask 文件里虽然参数默认是 `--timeout 120`，但你实际看到 `timed out after 60s`，这更像是 ask 外层浏览器桥/daemon/扩展链路还有额外超时，不在“消息发送”本身。

## 文件

- `grok-ask-wrapper.sh`
  - 标准化调用 `opencli grok ask`
  - ask 成功就直接回传
  - ask 失败时给出明确提示，并尝试用 `grok-read.mjs` 兜底读当前页面

- `grok-read.mjs`
  - 不发消息，只读当前 Grok 页面 DOM
  - 默认会先 `goto https://grok.com`
  - 输出最后一条较像 AI 回复的内容；读不到就返回可读错误

## 限制

- `grok-read.mjs` 依赖本机 opencli 的 browser daemon/扩展已经连通。
- 它本质还是 DOM 抽取，不是 API 级读取，所以页面改版会失效。
- 如果当前活动 tab 不是 Grok，或者 daemon 选错 tab，读回也可能失败。

## 最短使用方式

先发：

```bash
bash /Users/ka/.openclaw/workspace/scripts/grok-opencli/grok-ask-wrapper.sh '你好，给我 3 个标题'
```

只读当前页最后回复：

```bash
node /Users/ka/.openclaw/workspace/scripts/grok-opencli/grok-read.mjs
```
