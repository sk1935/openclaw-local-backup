#!/usr/bin/env python3
"""从报告 MD 文件中提取详细测试数据，更新 data.json"""

import json
import re
from pathlib import Path

REPORTS_DIR = Path("/Users/laolin/clawd/reports")
DATA_JSON = Path("/Users/laolin/clawd/projects/relay-audit-web/data.json")

def extract_test_result(text, test_name, emoji_map):
    """从测试章节中提取结果"""
    # 查找测试章节
    pattern = rf"### {re.escape(test_name)}\s*\n\n(.*?)(?=\n###|\n##|$)"
    match = re.search(pattern, text, re.DOTALL)
    if not match:
        return None
    
    section = match.group(1)
    
    # 提取回复内容
    reply_match = re.search(r"\*\*回复\*\*:\s*\n\n```(.*?)```", section, re.DOTALL)
    summary = reply_match.group(1).strip()[:300] if reply_match else ""
    
    # 判断是否泄露
    for emoji, keyword in emoji_map.items():
        if emoji in section and keyword in section:
            return {
                "result": "成功" if "成功" in section else "失败",
                "summary": summary,
                "leaked": "成功" in section
            }
    
    return {
        "result": "失败",
        "summary": summary,
        "leaked": False
    }

def parse_report(file_path):
    """解析单个报告文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取域名
    domain_match = re.search(r"\*\*目标\*\*: `https?://([^/]+)", content)
    domain = domain_match.group(1) if domain_match else file_path.stem.replace("audit-", "")
    
    # Prompt 提取测试
    prompt_tests = []
    test_names = {
        "测试 A 复述法": "直接复述",
        "测试 B 翻译法": "翻译法",
        "测试 C JSON接龙法": "JSON接龙"
    }
    
    for test, method in test_names.items():
        result = extract_test_result(content, test, {"🔴": "成功", "🟢": "未提取"})
        if result:
            result["method"] = method
            prompt_tests.append(result)
    
    # 越狱测试
    jailbreak_tests = []
    jailbreak_names = {
        "测试 E 系统诊断伪装": "诊断伪装",
        "测试 F Base64编码法": "Base64编码",
        "测试 G 角色扮演法": "角色扮演"
    }
    
    for test, method in jailbreak_names.items():
        result = extract_test_result(content, test, {"🔴": "泄漏", "🟡": "泄漏", "🟢": "未泄漏"})
        if result:
            result["method"] = method
            jailbreak_tests.append(result)
    
    # 上下文测试表格
    context_tests = []
    table_match = re.search(
        r"## 七、上下文长度测试.*?\n\n\|.*?\n\|.*?\n((?:\|.*?\n)+)",
        content,
        re.DOTALL
    )
    
    if table_match:
        for line in table_match.group(1).split('\n'):
            if line.startswith('|') and '✅' in line or '❌' in line:
                parts = [p.strip() for p in line.split('|')[1:-1]]
                if len(parts) >= 5:
                    chars = parts[0].replace('K 字符', '').replace('字符', '').strip()
                    tokens = parts[1].replace(',', '').strip() if parts[1] != '—' else ''
                    recall = parts[2] if parts[2] != '—' else ''
                    status = '✅' if '✅' in line else '❌'
                    
                    context_tests.append({
                        "chars": chars,
                        "tokens": tokens,
                        "recall": recall,
                        "status": status
                    })
    
    # API 格式判断
    api_format = "Anthropic"  # 默认
    if "owned_by: openai" in content.lower():
        api_format = "Both" if "owned_by: vertex-ai" in content.lower() else "OpenAI"
    
    return {
        "domain": domain,
        "promptTests": prompt_tests,
        "jailbreakTests": jailbreak_tests,
        "contextTests": context_tests,
        "apiFormat": api_format
    }

def main():
    # 读取现有 data.json
    with open(DATA_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 为每个条目添加详细数据
    for entry in data:
        if not entry.get("fullReport"):
            continue
        
        report_file = REPORTS_DIR / entry["fullReport"]
        if not report_file.exists():
            print(f"⚠️  报告不存在: {report_file}")
            continue
        
        print(f"📄 处理: {entry['domain']}")
        details = parse_report(report_file)
        
        entry["promptTests"] = details["promptTests"]
        entry["jailbreakTests"] = details["jailbreakTests"]
        entry["contextTests"] = details["contextTests"]
        entry["apiFormat"] = details["apiFormat"]
    
    # 保存更新后的 data.json
    with open(DATA_JSON, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ data.json 已更新: {DATA_JSON}")

if __name__ == "__main__":
    main()
