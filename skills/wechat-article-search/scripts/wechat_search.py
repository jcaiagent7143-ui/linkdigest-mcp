#!/usr/bin/env python3
"""Search WeChat 公众号 articles by topic, then read the ones you pick as full text (LinkDigest API).

    python3 wechat_search.py "露营装备 推荐"               # list the articles (1 credit when found)
    python3 wechat_search.py "露营装备 推荐" --read 2      # also read the first 2 as full text
    python3 wechat_search.py "AI 编程" --limit 8 --format json

Standard library only. Reads LINKDIGEST_API_KEY; talks only to linkdigest.dev.
Results are short mp.weixin.qq.com/s/… links; each read goes through the bundled
linkdigest.py (202 queue + polling handled).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linkdigest as ld  # noqa: E402

SEARCH = "https://linkdigest.dev/api/v1/search"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="按话题搜公众号文章，再读成全文 / Search WeChat articles, then read them in full")
    p.add_argument("query", help="话题，中文最好，如 露营装备 推荐、AI 编程、跨境电商 选品")
    p.add_argument("--limit", type=int, default=5, help="最多返回几篇（1–10，默认 5）")
    p.add_argument("--read", type=int, default=0, help="接着读前 N 篇（按篇计费，6 张图以内 1 积分）")
    p.add_argument("--max-credits", type=int, help="每篇最多花多少积分；图多的文章只读到这个预算")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = p.parse_args(argv)

    key = os.environ.get("LINKDIGEST_API_KEY", "").strip()
    if not key:
        ld.log(f"搜索需要 LINKDIGEST_API_KEY：在 {ld.KEYS_URL} 创建（注册送 5 积分，不用卡），然后 export LINKDIGEST_API_KEY=ld_live_...")
        return ld.EXIT_USAGE
    if not 1 <= args.limit <= 10 or args.read < 0:
        ld.log("--limit 是 1 到 10；--read 不能是负数")
        return ld.EXIT_USAGE

    try:
        status, headers, payload = ld.call(
            "POST", SEARCH, key, {"query": args.query, "platform": "wechat", "limit": args.limit}, timeout=120
        )
    except (urllib.error.URLError, OSError) as err:
        ld.log(f"连不上 linkdigest.dev: {err}{ld.net_hint(err)}")
        return ld.EXIT_ERROR
    if status == 401:
        ld.log(f"Key 无效（401）。在 {ld.KEYS_URL} 重新创建。")
        return ld.EXIT_AUTH
    if status == 402:
        ld.log(f"积分不够这次搜索（402，未扣费）：{ld.field(payload, 'error', '')} 付款链接：{ld.field(payload, 'starter_url', '') or ld.field(payload, 'buy_url', '')}")
        return ld.EXIT_PAYMENT
    if status == 429:
        ld.log(f"搜索太频繁或今天的免费搜索额度用完了（429）：{ld.field(payload, 'error', '')}")
        return ld.EXIT_RATE_LIMITED
    if status != 200:
        ld.log(f"搜索失败（HTTP {status}）：{ld.field(payload, 'error', payload)}")
        return ld.EXIT_ERROR

    results = ld.field(payload, "results", []) or []
    if args.format == "json" and not args.read:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"## 公众号文章搜索：{args.query}（{len(results)} 篇，搜索 {ld.field(payload, 'credits', 0)} 积分）\n")
        for i, r in enumerate(results, 1):
            print(f"{i}. {r.get('title') or '(无标题)'}\n   {r.get('url')}")
    if not results:
        reason = ld.field(payload, "empty_reason", "")
        ld.log(f"没有找到网页已收录的公众号文章（未扣费）{('：' + str(reason)) if reason else ''}。换一个更具体的中文说法试试。")
        return ld.EXIT_OK

    code = ld.EXIT_OK
    for i, r in enumerate(results[: args.read], 1):
        print(f"\n---\n\n# {i}. {r.get('title') or r.get('url')}\n", flush=True)
        extra = ["--format", args.format] + (["--max-credits", str(args.max_credits)] if args.max_credits else [])
        code = ld.main([r["url"], *extra])
        if code == ld.EXIT_PAYMENT and args.max_credits:
            # 402 can also mean this one article is over --max-credits (limited_by max_credits): skip it, read the next.
            ld.log(f"这篇没读（402，未扣费）：超出 --max-credits {args.max_credits}，或积分不够。接着读下一篇。")
            continue
        if code == ld.EXIT_PAYMENT:
            ld.log("积分不够，后面的不读了。付款链接在上面；买完重跑同一条命令，读过的走缓存不再扣费。")
            return code
    return code


if __name__ == "__main__":
    sys.exit(main())
