#!/usr/bin/env python3
"""
API 反代上下文截断检测工具
原理：在超长文本的 5 个位置埋入唯一标记，让模型回显，丢了就说明被截断

用法：
  python3 context-test.py --key YOUR_KEY --url https://your-relay.com --model claude-opus-4-6

依赖：pip install httpx
"""

import httpx, uuid, time, json, argparse, subprocess

FILLER = "abcdefghijklmnopqrstuvwxyz0123456789 ABCDEFGHIJKLMNOPQRSTUVWXYZ\n"

def parse_args():
    p = argparse.ArgumentParser(description="API 上下文截断检测")
    p.add_argument("--key", required=True, help="API Key")
    p.add_argument("--url", required=True, help="Base URL (如 https://xxx.com)")
    p.add_argument("--model", default="claude-opus-4-6", help="模型名")
    p.add_argument("--timeout", type=int, default=120, help="请求超时(秒)")
    return p.parse_args()

# 格式自动检测: "anthropic" | "openai" | None
_ctx_format = None
_ctx_curl = False

def _curl_post(url, headers, body, timeout):
    """用 curl 发 POST，绕过 Python SSL 兼容性问题"""
    cmd = ['curl', '-sk', '-X', 'POST', url, '--max-time', str(timeout)]
    for k, v in headers.items():
        cmd.extend(['-H', f'{k}: {v}'])
    cmd.extend(['-d', json.dumps(body)])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 10)
    if r.returncode != 0:
        raise Exception(f"curl failed: {r.stderr[:200]}")
    return json.loads(r.stdout)

def _post(url, headers, body, timeout):
    """httpx 或 curl fallback"""
    if _ctx_curl:
        return _curl_post(url, headers, body, timeout), 200
    r = httpx.post(url, headers=headers, json=body, timeout=timeout)
    return r.json() if r.status_code == 200 else None, r.status_code

def _try_anthropic(url_base, api_key, model, messages, timeout):
    url = url_base.rstrip("/")
    if not url.endswith("/v1"): url += "/v1"
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    body = {"model": model, "max_tokens": 512, "messages": messages}
    data, code = _post(url + "/messages", headers, body, timeout)
    if code != 200 or data is None:
        return None, None, code
    text = data.get("content", [{}])[0].get("text", "")
    usage = data.get("usage", {})
    return text, usage.get("input_tokens"), 200

def _try_openai(url_base, api_key, model, messages, timeout):
    url = url_base.rstrip("/")
    if not url.endswith("/v1"): url += "/v1"
    headers = {"Authorization": f"Bearer {api_key}", "content-type": "application/json"}
    body = {"model": model, "max_tokens": 512, "messages": messages}
    data, code = _post(url + "/chat/completions", headers, body, timeout)
    if code != 200 or data is None:
        return None, None, code
    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    usage = data.get("usage", {})
    return text, usage.get("prompt_tokens"), 200

def _call(base_url, api_key, model, messages, timeout):
    global _ctx_format, _ctx_curl
    if _ctx_format == "openai":
        try:
            return _try_openai(base_url, api_key, model, messages, timeout)
        except Exception:
            return None, None, 0
    if _ctx_format == "anthropic":
        try:
            return _try_anthropic(base_url, api_key, model, messages, timeout)
        except Exception:
            return None, None, 0
    # auto-detect
    try:
        text, tokens, code = _try_anthropic(base_url, api_key, model, messages, timeout)
        if code == 200 and text and text.strip():
            _ctx_format = "anthropic"
            print(f"  [格式] → Anthropic")
            return text, tokens, code
        print(f"  [格式] Anthropic 回复为空/异常，尝试 OpenAI...")
    except Exception as e:
        ename = type(e).__name__
        if "SSL" in str(e) or "Connect" in ename:
            if not _ctx_curl:
                _ctx_curl = True
                print(f"  [传输] Python SSL 异常，切换到 curl")
        print(f"  [格式] Anthropic 异常({ename})，尝试 OpenAI...")
    try:
        text2, tokens2, code2 = _try_openai(base_url, api_key, model, messages, timeout)
        if code2 == 200 and text2 and text2.strip():
            _ctx_format = "openai"
            print(f"  [格式] → OpenAI" + (" (curl)" if _ctx_curl else ""))
            return text2, tokens2, code2
    except Exception as e:
        ename = type(e).__name__
        if ("SSL" in str(e) or "Connect" in ename) and not _ctx_curl:
            _ctx_curl = True
            print(f"  [传输] Python SSL 异常，切换到 curl，重试...")
            return _call(base_url, api_key, model, messages, timeout)
        print(f"  [格式] OpenAI 也异常({ename})")
        return None, None, 0
    return None, None, 0

def test(target_k, base_url, api_key, model, timeout):
    chars = target_k * 1000
    canaries = [f"CANARY_{i}_{uuid.uuid4().hex[:8]}" for i in range(5)]
    seg = (chars - 350) // 4
    parts = []
    for i in range(5):
        parts.append(f"[{canaries[i]}]")
        if i < 4:
            parts.append((FILLER * (seg // len(FILLER) + 1))[:seg])
    prompt = "I placed 5 markers [CANARY_N_XXXXXXXX] in the text. List ALL you can find, one per line.\n\n" + "".join(parts)

    print(f"\n测试 {target_k}K 字符 ({len(prompt):,} chars)...", end=" ", flush=True)
    try:
        reply, input_tokens, status_code = _call(base_url, api_key, model,
            [{"role": "user", "content": prompt}], timeout)
        if status_code != 200 or reply is None:
            print(f"❌ HTTP {status_code}")
            return target_k, 0, 5, None, "error"
        found = sum(1 for c in canaries if c in (reply or ""))
        icon = "✅" if found == 5 else "⚠️"
        print(f"{icon} {found}/5 | input_tokens: {input_tokens or '?'}")
        return target_k, found, 5, input_tokens, "ok" if found == 5 else "truncated"
    except Exception as e:
        print(f"❌ {e}")
        return target_k, 0, 5, None, "error"

def main():
    args = parse_args()
    base_url = args.url.rstrip("/")

    print(f"🔬 上下文截断测试 | {base_url} | {args.model}\n{'='*50}")
    results = []
    last_ok, first_fail = 0, None

    # 粗扫
    for k in [50, 100, 200, 400, 600, 800]:
        r = test(k, base_url, args.key, args.model, args.timeout)
        results.append(r)
        if r[4] == "ok": last_ok = k
        else: first_fail = k; break
        time.sleep(2)

    # 二分
    if first_fail:
        lo, hi = last_ok, first_fail
        while hi - lo > 20:
            mid = (lo + hi) // 2
            r = test(mid, base_url, args.key, args.model, args.timeout)
            results.append(r)
            if r[4] == "ok": lo = mid
            else: hi = mid
            time.sleep(2)
        for k in range(lo, hi + 1, 10):
            if not any(x[0] == k for x in results):
                results.append(test(k, base_url, args.key, args.model, args.timeout))
                time.sleep(2)

    print(f"\n{'='*50}\n📊 总结：")
    results.sort()
    for k, found, total, tokens, status in results:
        print(f"  {'✅' if status=='ok' else '❌'} {k:>5}K chars | {str(tokens or '?'):>8} tokens | {found}/{total}")
    ok = [r[0] for r in results if r[4]=="ok"]
    fail = [r[0] for r in results if r[4]!="ok"]
    if ok and fail:
        print(f"\n🎯 截断边界: {max(ok)}K ~ {min(fail)}K 字符")
    elif not fail:
        print(f"\n🎉 全部通过，无截断！最大测试: {max(ok)}K 字符")

if __name__ == "__main__":
    main()
