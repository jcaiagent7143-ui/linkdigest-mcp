---
name: wechat-article-search
description: "公众号文章搜索 + 全文提取 / Search WeChat Official Account articles by topic, then read them in full. 给一个话题（如 露营装备 推荐、跨境电商 选品），返回网页已收录的公众号文章（mp.weixin.qq.com/s/ 短链接）和标题；再挑几篇读成全文 Markdown，连文章里每张图上的字（长图、截图、表格、海报）一起读出，附作者、发布日期和要点（每条附原文核对）。用于选题调研、行业资料收集、竞品公众号整理。搜到文章每次 1 积分（搜不到不扣）；读一篇 6 张图以内 1 积分，每多 6 张图 +1。不登录微信、不要 Cookie。需要 LinkDigest API Key（注册送 5 积分，不用绑卡）。"
version: 1.0.0
homepage: https://linkdigest.dev/zh/gongzhonghao-wenzhang-api?ref=skill-wechat-article-search
metadata: {"openclaw":{"requires":{"anyBins":["python3"]},"primaryEnv":"LINKDIGEST_API_KEY","envVars":[{"name":"LINKDIGEST_API_KEY","required":true,"description":"LinkDigest API Key（ld_live_ 开头），在 https://linkdigest.dev/signin?ref=skill-wechat-article-search&next=/app/keys 创建，注册送 5 积分，不用绑卡"}],"homepage":"https://linkdigest.dev/zh/gongzhonghao-wenzhang-api"}}
required_environment_variables:
  - name: LINKDIGEST_API_KEY
    prompt: "LinkDigest API key (starts with ld_live_)"
    help: "https://linkdigest.dev/signin?ref=skill-wechat-article-search&next=/app/keys"
    required_for: "searching and reading WeChat articles; sign-up gives 5 free credits, no card"
---

# 公众号文章搜索 (WeChat article search → full text)

WeChat's own search lives inside the app (搜一搜) and needs a WeChat login. This skill **finds** 公众号 articles on a topic from what the public web has indexed, then **reads** the ones worth reading as full text through LinkDigest — body, every image's text, author and date.

```bash
export LINKDIGEST_API_KEY=ld_live_...   # https://linkdigest.dev/signin?ref=skill-wechat-article-search&next=/app/keys — 5 free credits
python3 {baseDir}/scripts/wechat_search.py "露营装备 推荐"                              # 1. list (1 credit when it finds articles)
python3 {baseDir}/scripts/wechat_search.py "露营装备 推荐" --read 2 --max-credits 3     # 2. list + read the first two, at most 3 credits each
```

The key stays in the environment or the OpenClaw skill `env`; never paste it into chat or code.

## Workflow for the agent

1. **Search.** Run the script with the user's topic; Chinese wording finds the most. Output: a numbered list of titles and short `https://mp.weixin.qq.com/s/…` links (the long `?__biz=…` form is left out: WeChat often answers it with a verification page). 1 credit when it finds articles, 0 when it finds none.
2. **Pick.** Show the list. If the user named a number ("read the top 3"), use `--read 3`; otherwise ask which ones, or read single links with `python3 {baseDir}/scripts/linkdigest.py "<link>"`.
3. **Read.** Each read returns the article as Markdown: the full body, the text in every image it read (with what the image shows), author, date, and key points, each checked against the article (✓ / ✗). Articles with many images take a minute or two (HTTP 202); the script polls until done.
4. **Report.** Hand the text over as-is; keep image text separate from the body; say how many credits were used (stderr, last line). If a read stopped at the budget, the Coverage section says which images were not read.

## Cost

| Step | Credits |
| --- | --- |
| Search that finds articles | 1 |
| Search that finds nothing | 0 |
| Read an article with up to 6 images | 1 |
| Each further 6 images | +1 |
| An article anyone has read before (cache) | 0 |
| An article that can't be read | 0 |

`--max-credits 3` caps each article: the whole body is still read, and images past the budget are skipped and listed. Measured 2026-12-06: 露营装备 推荐 found 5 articles for 1 credit; the first, with 43 images, read in full for 8 credits; another, with 17 images, read under `--max-credits 2` for 2 credits (12 of 17 images, the full body). When credits run out a read answers **402 and charges nothing**; stderr carries the pay links. The smallest top-up is **50 credits for ¥9.9 (支付宝 Alipay) or $1.50 (card)**, one-time, never expires.

## Limits — say these instead of guessing

- It searches what the web has indexed of public 公众号 articles, not WeChat's in-app search: not every article, not ranked by reads. A specific Chinese phrase finds the most.
- An empty list means nothing indexed matched; nothing unrelated is padded in.
- Read counts (阅读数), likes and comments are not returned: WeChat shows them only inside the app.
- Deleted articles, articles WeChat shows only to signed-in readers, and articles behind its verification page are answered `422` with the reason and cost nothing. A long `?__biz=…` link the user pastes may hit that page: ask for the share link (⋯ → 复制链接) or the `/s/` form.
- A free account can run 10 searches a day of its own; bought credits have no daily limit.
- Exit codes: 0 ok · 2 usage / no key · 3 bad key · 4 out of credits (402, not charged) · 5 unreadable link · 6 rate limited · 7 timed out (re-fetch with `linkdigest.py --job-id <id>`, no double charge).

## JSON instead of Markdown

`--format json` prints the search response (`{"query","platform":"wechat","results":[{"url","title"}],"credits"}`), and with `--read` each article's full JSON (`title`, `author`, `posted_at`, `caption` = the body, `images[]` with `description` and `ocr`, `key_points[]` and `key_point_support`, `coverage`, `credits`, `cached`).

HTTP, if Python isn't available:

```bash
curl -sS -X POST https://linkdigest.dev/api/v1/search \
  -H "Authorization: Bearer $LINKDIGEST_API_KEY" -H "Content-Type: application/json" \
  -d '{"query": "露营装备 推荐", "platform": "wechat", "limit": 5}'
```

## Privacy

Sends only the topic and the chosen links to linkdigest.dev. Never asks for or uses a WeChat account, cookie or login. Text results are cached by link. Details: https://linkdigest.dev/privacy

Also as remote MCP (`https://linkdigest.dev/mcp`, tools `search_links` with platform `wechat` and `digest_url`). Support: support@linkdigest.dev
