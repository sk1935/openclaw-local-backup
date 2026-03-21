#!/usr/bin/env python3
import os
import re
import shutil
from pathlib import Path

BASE = Path('/Users/ka/.openclaw/workspace/skills')
REPOS = [
    'Agent-Reach','api-relay-audit','bitget-wallet-skill','browser-use-skill','grok-bridge','nblm','tech-news-digest',
    'x-content-pipeline','x-profile-analyzer','x-skills','x-tweet-fetcher','zk-x-writer'
]

# minimal extra checks by repo
BIN_CHECKS = {
    'x-profile-analyzer': ['python3'],
    'tech-news-digest': ['python3'],
    'api-relay-audit': ['python3', 'curl', 'openssl'],
    'nblm': ['python3'],
}

ok = 0
warn = 0
fail = 0

print(f'Skills doctor @ {BASE}')
print('=' * 72)

for r in REPOS:
    d = BASE / r
    if not d.exists():
        print(f'[FAIL] {r}: missing directory')
        fail += 1
        continue

    skill_md = d / 'SKILL.md'
    readme = d / 'README.md'
    sub_skills = list(d.glob('*/SKILL.md'))

    if skill_md.exists() or sub_skills:
        status = 'OK'
        ok += 1
    elif readme.exists():
        status = 'WARN'
        warn += 1
    else:
        status = 'FAIL'
        fail += 1

    details = []
    if skill_md.exists():
        details.append('root SKILL.md')
    if sub_skills:
        details.append(f'sub-skills={len(sub_skills)}')
    if readme.exists():
        details.append('README')

    # git status
    git_dir = d / '.git'
    if git_dir.exists():
        details.append('git')

    # dependency checks
    missing_bins = []
    for b in BIN_CHECKS.get(r, []):
        if shutil.which(b) is None:
            missing_bins.append(b)
    if missing_bins:
        details.append('missing_bins=' + ','.join(missing_bins))
        if status == 'OK':
            status = 'WARN'
            ok -= 1
            warn += 1

    print(f'[{status}] {r}: ' + '; '.join(details))

print('=' * 72)
print(f'SUMMARY: ok={ok} warn={warn} fail={fail}')

if fail > 0:
    raise SystemExit(2)
elif warn > 0:
    raise SystemExit(1)
else:
    raise SystemExit(0)
