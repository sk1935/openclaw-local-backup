#!/usr/bin/env python3
import datetime as dt
import json
import pathlib
import subprocess

WS = pathlib.Path('/Users/ka/.openclaw/workspace')
MEM = WS / 'memory'
TODAY = dt.datetime.now().strftime('%Y-%m-%d')
MEM_FILE = MEM / f'{TODAY}.md'
LOG = WS / 'logs' / f'daily-review-{TODAY}.log'


def run(cmd: str):
    p = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def git_activity() -> str:
    cmd = "git -C /Users/ka/.openclaw/workspace log --since='24 hours ago' --pretty=format:'- %h %s'"
    code, out = run(cmd)
    if code != 0:
        return '无法读取 git 记录'
    return out.strip() or '过去24小时无提交'


def skills_health():
    code, out = run('python3 /Users/ka/.openclaw/workspace/scripts/skills_doctor.py')
    status = 'OK' if code == 0 else ('WARN' if code == 1 else 'FAIL')
    return status, out.strip()


def x_perf_summary() -> str:
    f = WS / 'data' / 'x-performance-latest.json'
    if not f.exists():
        return '未接入自动抓取（缺 data/x-performance-latest.json）'
    try:
        data = json.loads(f.read_text(encoding='utf-8'))
    except Exception as e:
        return f'读取失败: {e}'
    keys = ['post_url', 'impressions', 'likes', 'reposts', 'replies', 'bookmarks', 'follows']
    parts = [f"{k}={data.get(k)}" for k in keys if k in data]
    return '; '.join(parts) if parts else '数据文件存在但字段为空'


def ensure_mem_file():
    MEM.mkdir(parents=True, exist_ok=True)
    (WS / 'logs').mkdir(parents=True, exist_ok=True)
    if not MEM_FILE.exists():
        MEM_FILE.write_text(f'# {TODAY}\n\n', encoding='utf-8')


def main():
    ensure_mem_file()
    status, health = skills_health()
    activity = git_activity()
    perf = x_perf_summary()
    now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    block = f"""
## 每日复盘（自动）
- 时间：{now}
- skills 健康：{status}

### 1) skills_doctor 输出
```text
{health}
```

### 2) 过去24h 代码/文档动作
{activity}

### 3) 昨日内容表现摘要
- {perf}

### 4) 明日优先动作（自动建议）
1. 先跑一轮选题评分卡（`templates/topic-scorecard.md`）
2. 发文后 24h 按模板复盘（`templates/post-review-24h.md`）
3. 若 skills 健康非 OK，优先修复依赖和路径
"""

    with MEM_FILE.open('a', encoding='utf-8') as f:
        f.write(block + '\n')

    LOG.write_text(block, encoding='utf-8')
    print(f'daily review written -> {MEM_FILE}')


if __name__ == '__main__':
    main()
