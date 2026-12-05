---
name: creator-benchmark-report
description: "对标账号报告 · Creator benchmark report. Give 3+ videos or posts by ONE creator (Douyin, Xiaohongshu, TikTok, YouTube, Instagram, Lemon8) and get one report: what they make, how their videos open, how they sell, which posts took off and why, and a playbook to copy, every claim backed by a quote checked in the video. Use when the user studies a competitor or benchmark creator, asks why a creator's videos go viral, or wants ideas for their own next videos from a creator's proven formats."
version: 1.0.0
homepage: https://linkdigest.dev/zh/duibiao-zhanghao
metadata: {"openclaw":{"requires":{"anyBins":["python3"]},"primaryEnv":"LINKDIGEST_API_KEY","envVars":[{"name":"LINKDIGEST_API_KEY","required":true,"description":"LinkDigest API key (starts with ld_live_), from https://linkdigest.dev/signin?ref=skill-creator-benchmark-report&next=/app/keys — sign-up gives 5 free credits, no card"}],"homepage":"https://linkdigest.dev/zh/duibiao-zhanghao"}}
required_environment_variables:
  - name: LINKDIGEST_API_KEY
    prompt: "LinkDigest API key (starts with ld_live_)"
    help: "https://linkdigest.dev/signin?ref=skill-creator-benchmark-report&next=/app/keys"
    required_for: "reading the videos and writing the report; sign-up gives 5 free credits, no card"
---

# Creator benchmark report / 对标账号报告

People who study a competitor or a creator they admire read that creator's videos one by one. This skill reads them all and writes **one report** about the creator. When at least 3 links in a batch, and 70% or more of them, come from the same creator, LinkDigest writes a creator report instead of a plain comparison:

- **The numbers, counted by code:** videos read, date range, median and top likes, median length, and which videos stand out against this creator's own median.
- **What they make, how they open, their formats, how they sell or lead viewers on.**
- **Why the standout videos took off,** and **a playbook** you can follow.
- **Every point quotes the video it comes from,** and each quote is checked word for word (✓ found, ✗ not found).

## Run it

```bash
export LINKDIGEST_API_KEY=ld_live_...   # https://linkdigest.dev/signin?ref=skill-creator-benchmark-report&next=/app/keys — 5 free credits

# Three videos by one creator (a workplace-English creator on Douyin) → one creator report
python3 {baseDir}/scripts/compare.py \
  https://www.douyin.com/video/7485928435970346290 \
  https://www.douyin.com/video/7541353403516144953 \
  https://www.douyin.com/video/7594810869997980928

# Your own list: one link (or a whole share text) per line
python3 {baseDir}/scripts/compare.py --file links.txt
```

The report is Markdown on stdout; the last stderr line says the credits used. `--format json` returns the batch JSON instead.

For the agent:
1. **Collect 3 or more links by the same creator.** Share links work too, including Douyin and Xiaohongshu share texts with the extra words around the link. Mixed creators get a normal comparison instead.
2. **Run `compare.py`** and show the report as it comes. Do not rewrite the quotes; ✓ means the words were found in that video.
3. **Report the credits used** (last stderr line).

## Platforms

Douyin (抖音), Xiaohongshu (小红书, use the share link copied from the app), TikTok, YouTube, Instagram, X, Bilibili and Lemon8 posts. LinkDigest reads only public posts and never needs your login. A post the platform refuses to show is reported and costs nothing.

## Cost

| Step | Credits |
| --- | --- |
| A link anyone has read before (cache) | 0 |
| A new video under 1 min / 3 min | 2 / 4 |
| The report | 1 per started 10 links |
| A link that can't be read | 0 |

The three example links above are cached, so running the example costs only the report (1 credit). When credits run out a read answers 402 and nothing is charged.

## In the console

Signed in at https://linkdigest.dev, the same report is one click once you've read 3 of a creator's videos (「我读过的」 page). There a ¥49 deep report adds three ideas for your own next videos, each built on the creator's proven structure and backed by checked quotes.
