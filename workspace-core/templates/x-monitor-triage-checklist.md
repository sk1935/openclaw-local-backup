# x-monitor triage checklist

只在下面任一条件成立时，才值得发 Discord / 写长日志：

1. 命中高价值内容
- 有明确新工具 / 新 workflow / 新数据源 / 新自动化玩法
- 对 ka 的 X 写作或开发链路有直接可复用价值
- 不是纯玩笑、纯转发、低信息量感叹

2. 链路异常
- RSS 多源同时失败
- x-tweet-fetcher 单条/时间线失败且无法确认最新状态
- browser fallback 也失败，导致监控失真
- 连续失败计数达到告警阈值

3. 状态变化
- watchlist 变更
- 价值阈值/推送规则变更
- fallback 策略切换

如果以上都不成立：
- 只更新 state 文件
- 只在 daily memory 做一句汇总
- 不发 Discord
- 不写长段“本轮无事发生”描述
