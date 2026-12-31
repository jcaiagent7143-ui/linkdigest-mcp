# LinkDigest: Xiaohongshu (RedNote), Douyin and Bilibili MCP server and API, video to text for AI agents

[![jcaiagent7143-ui/linkdigest-mcp MCP server](https://glama.ai/mcp/servers/jcaiagent7143-ui/linkdigest-mcp/badges/score.svg)](https://glama.ai/mcp/servers/jcaiagent7143-ui/linkdigest-mcp)
[![PyPI](https://img.shields.io/pypi/v/linkdigest-mcp)](https://pypi.org/project/linkdigest-mcp/)

**中文文档：[README.zh-CN.md](README.zh-CN.md)** — 小红书 MCP / 抖音 MCP / B站 MCP、小红书 API、抖音视频转文字、B站字幕提取：MCP 服务器 + API、Python SDK、命令行，价格以人民币标注。

**LinkDigest reads Xiaohongshu (RedNote, 小红书), Douyin (抖音), Bilibili (B站), Kuaishou (快手), Weibo (微博),
WeChat Official Account articles (公众号), Toutiao (今日头条), TikTok, YouTube, X and Instagram links as text an AI
agent can use:** a timed transcript of the video (video to text, 视频转文字, 文案提取), the text inside every image
and frame (OCR), the caption, top comments, metadata and key points with quotes checked against the post.
No Chinese phone number, account or cookies. It is a hosted MCP server for Claude Code, Cursor, Codex, Gemini CLI
and VS Code, a DeepSeek Harness (dsh) plugin, a REST API, a Python and a JavaScript SDK, and 54 agent skills.

*This repository is published and maintained by LinkDigest, which runs the hosted service. The SDK, CLI, skills and
examples here are MIT; the reading engine behind the API is not open source, and reads are paid in credits (new
accounts get free credits, links already read by anyone cost 0).* Website: [linkdigest.dev](https://linkdigest.dev/?ref=github) ·
[API docs](https://linkdigest.dev/docs?ref=github-mcp) · [pricing](https://linkdigest.dev/pricing?ref=github-mcp) · [setup for Claude, Cursor, WorkBuddy, Dify, n8n](https://linkdigest.dev/ai-agent?ref=github-mcp) · MCP registry: `dev.linkdigest/linkdigest`

## In ChatGPT: no key, no setup file

LinkDigest is listed in ChatGPT's plugin directory. [Open its plugin page](https://chatgpt.com/plugins/plugin_asdk_app_6b1897ff631481918f03990cd1b4648c) (or open Plugins in ChatGPT and search
for LinkDigest), press Connect, sign in once, then paste a link in the chat:

> Use LinkDigest to read this Douyin video and tell me what it says: https://v.douyin.com/VeXgdE_QwTE

Steps and questions: [linkdigest.dev/ai-agent/chatgpt](https://linkdigest.dev/ai-agent/chatgpt?ref=github-mcp). LinkDigest is an
independent product, not one of OpenAI's.

## Quick start: no key, runs as written

These three links have been read before, so they cost nothing and come back in about a second as Markdown:

```bash
# A Xiaohongshu (RedNote) image note: every image read, text found inside them, key points
curl -sL "https://linkdigest.dev/read/https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"

# A Douyin video's transcript (抖音视频转文字)
curl -sL "https://linkdigest.dev/read/https://v.douyin.com/VeXgdE_QwTE"

# A Bilibili video's transcript (B站视频转文字)
curl -sL "https://linkdigest.dev/read/https://www.bilibili.com/video/BV1pGWT6DEg6"
```

Without a key, one new (not yet read) link per visitor is read as a short preview. Use a real share link
from the app; a made-up post ID is refused with a `sample_url` to try instead.

**Then connect Claude Code or Codex. No key:** paste the lines in a terminal, the browser opens a sign-in page, approve once.

```bash
# Claude Code
claude mcp add --scope user --transport http linkdigest https://linkdigest.dev/mcp/oauth
claude mcp login linkdigest

# Codex
codex mcp add linkdigest --url https://linkdigest.dev/mcp/oauth
```

If your Claude Code has no `mcp login`, start `claude`, type `/mcp`, pick linkdigest and choose Authenticate.

**In DeepSeek Harness (dsh) it is a plugin. No key either:** add it, then press Connect LinkDigest on the plugin's page and
approve once in the browser.

```bash
dsh plugin --profile web add github:jcaiagent7143-ui/linkdigest-mcp
```

In the app itself: Plugins → Add plugin → Install a third-party plugin, with `github:jcaiagent7143-ui/linkdigest-mcp`.

Every other client, and scripts and servers without a browser, use a key from [linkdigest.dev/app/keys](https://linkdigest.dev/signin?ref=github-mcp&next=/app/keys): see [Install](#install).

**Or call the API** from Python (`pip install linkdigest-mcp`) or JavaScript (`js/`):

```python
from linkdigest import LinkDigest   # LINKDIGEST_API_KEY in the environment
d = LinkDigest().digest("https://v.douyin.com/VeXgdE_QwTE", depth="script")
print(d.markdown)
```

## Supported platforms

| Platform | What comes back | Try it (cached, 0 credits) |
|---|---|---|
| Xiaohongshu / RedNote 小红书 | image notes (every image read, OCR) and video notes; creator profiles | [sample note](https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share) |
| Douyin 抖音 | video transcript, on-screen text, image notes (图文) | `https://v.douyin.com/VeXgdE_QwTE` |
| Bilibili B站 | video transcript, b23.tv short links, plays / coins / danmaku counts | `https://www.bilibili.com/video/BV1pGWT6DEg6` |
| Kuaishou 快手 | videos and image posts (图集) | |
| Weibo 微博 | text, photos, video, top comments | `https://m.weibo.cn/detail/5351369302084798` |
| WeChat 公众号 | the full article, every image read | |
| Toutiao 今日头条 | articles and videos | |
| TikTok, YouTube, X, Instagram | transcript, images, caption | `https://www.youtube.com/watch?v=CEvIs9y1uog` |
| 小宇宙 / Apple Podcasts | episode transcripts | |
| Any web page or RSS feed | readable text and images | |

Not read: Zhihu, and Facebook by our servers. The full list with what each read includes is under
[Platforms](#platforms); live status per platform: [linkdigest.dev/api/v1/health/platforms](https://linkdigest.dev/api/v1/health/platforms).

## Search a topic, then read the posts

`search_links` finds posts on Xiaohongshu, Douyin, YouTube, X and the web and can read them in the same call:

```ts
import { LinkDigest } from "linkdigest";
const ld = new LinkDigest(); // LINKDIGEST_API_KEY
const found = await ld.search("牛肉面 探店", { platform: "douyin", limit: 10 });
```

**Bilibili video → Markdown notes** (timed outline, key points, transcript; multi-part batches): a single-file CLI in [`examples/bilibili`](examples/bilibili/) · B站视频 → Markdown 笔记：`examples/bilibili`。

[![What LinkDigest read from a 16-image Xiaohongshu note: 16 images read, 390 lines of text found inside them](assets/what-was-read.png)](https://linkdigest.dev/d/5d0e7837ec2742ea4ae07806d979f0ce?ref=github-mcp)

*Every digest comes with a receipt — how much was read, and a checked quote behind each key point. Works from Muse, Grok Bot, Manus Cue, Hermes, OpenClaw, Claude Code and Cursor: see [linkdigest.dev/connect](https://linkdigest.dev/connect?ref=github-mcp).*

## What this repository contains

The open parts: the Python SDK, the `linkdigest` command line and the `linkdigest-mcp` stdio server
([`python/`](python/), MIT), a LangChain tool and a LlamaIndex reader (in the SDK), the Dify
plugin source ([`dify/`](dify/)), the agent skill ([`skills/`](skills/)), examples, and the official MCP registry entry ([`server.json`](server.json)).
The hosted service behind `https://linkdigest.dev/mcp` and the API is operated by LinkDigest; its
reading engine is not open source.

## Recent updates

- **2026-12-31 · X in full.** A post comes with the rest of its thread, its long text to the last word, the first replies and the post it quotes; an article comes whole; an account's address (`x.com/<name>`) gives its newest posts, each with its whole text and counts. Many accounts on one page a day: the [`x-daily-digest`](skills/x-daily-digest) skill.
- **2026-12-31 · A plugin for DeepSeek Harness** that signs in with your browser, no key to paste: see [DeepSeek Harness](https://linkdigest.dev/zh/ai-agent/deepseek?ref=github-mcp) (Chinese).
- **2026-12-28 · 100 links in one batch** once credits were bought, and a public Bilibili favourites folder or course as one batch.
- **2026-12-26 · Every sentence with its second.** `transcript` comes one sentence per line; in a full read of a video that prints subtitles 88% of the lines are within one second and 98% within two. Names and terms are written the way the creator writes them on the picture.
- **2026-12-26 · 20,000 credits for apps** ($109 / ¥780), with 180 new reads an hour.
- **2026-11-28 · A warning before the credits run out.** A successful read carries `low_balance: true` and the pay links once what is left pays for fewer than three more reads of the same size, so an agent can tell its user before a run stops at a 402.

## Measured, not claimed

[Benchmark, 2026-11-14](benchmark/): 24 links sampled by rule before anything ran (Bilibili popular list; Douyin, Xiaohongshu and YouTube topic searches, 6 each), read four ways. LinkDigest got content on 23/24 (speech 16, text in picture 22, comments 6; one 3-hour YouTube video came back title-only). Jina Reader opened 14/24 posts (Xiaohongshu 0/6), a plain fetch 7/24, `yt-dlp` 12/24; none of the three got speech or picture text. Sampler, runner, scorer and per-link scores are in [`benchmark/`](benchmark/), so you can re-run it.

## The problem

Fetching a social link yourself returns nothing useful. Share URLs are tokenised
(`xsec_token`, `app_code_link`), the content lives in video and images rather
than HTML, and the server sends an app-download shell or a login wall instead of
the post.

```
$ curl -sL 'https://xhslink.com/o/1WiQ1QI6Uc0' | grep -o '<title>.*</title>'
<title>小红书 - 你的生活兴趣社区</title>
```

That title belongs to a 36 KB app shell (checked 2026-10-04). No caption, no images, no text of the note.

## Install

### Configuration by client

**Claude Code**

```
claude mcp add --transport http linkdigest \
  https://linkdigest.dev/mcp \
  --header "Authorization: Bearer ld_live_..."
```

**DeepSeek Harness (dsh)** — try one link first, nothing to install. Send it this; the link is a sample already read,
so it needs no key and costs nothing:

```
Open https://linkdigest.dev/read/https://v.douyin.com/VeXgdE_QwTE and tell me what this Douyin video says.
```

For every Douyin, Xiaohongshu or Bilibili link after that, connect it once. Both ways sign in through the browser, no key:

1. This repo is a plugin: Plugins → Add plugin → Install a third-party plugin, with
   `github:jcaiagent7143-ui/linkdigest-mcp` as the package name or address
   (`dsh plugin --profile web add github:jcaiagent7143-ui/linkdigest-mcp` on the command line). Then press Connect LinkDigest on
   the plugin's page, sign in and approve. It needs DeepSeek Harness 0.2.3 or later.
2. Or by hand: Plugins → switch on Connectors under Experimental plugins → the + in the Connectors group → Add MCP server.
   Name `linkdigest`, Connection URL, URL `https://linkdigest.dev/mcp/oauth`, Authentication OAuth. Save, then Connect.

On a server without a browser, set `LINKDIGEST_API_KEY` in the environment before the app starts: the plugin then uses that
key and asks for no sign-in.

The labels come from DeepSeek Harness's own repository (v0.4.0-rc.2, checked 2026-12-31); it is a developer preview, so
screens may change. Steps and a key: [LinkDigest in DeepSeek Harness](https://linkdigest.dev/ai-agent/deepseek).
LinkDigest is an independent product with no partnership with DeepSeek.

**Cursor, as a plugin** — this repo is a Cursor plugin (`.cursor-plugin/plugin.json` + `mcp.json` + `skills/`).
Install it from [cursor.directory](https://cursor.directory), then set the key once in your shell:

```
export LINKDIGEST_API_KEY=ld_live_...
```

The plugin's `mcp.json` reads `${LINKDIGEST_API_KEY}`; no key is stored in the repo. Without it,
the tool still lists and `tools/call` returns a 401 that says where to get one.

**Cursor, by hand** — `~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "linkdigest": {
      "url": "https://linkdigest.dev/mcp",
      "headers": { "Authorization": "Bearer ld_live_..." }
    }
  }
}
```

**Codex CLI**

```
export LINKDIGEST_API_KEY=ld_live_...
codex mcp add linkdigest --url https://linkdigest.dev/mcp --bearer-token-env-var LINKDIGEST_API_KEY
```

which writes this to `~/.codex/config.toml`:

```toml
[mcp_servers.linkdigest]
url = "https://linkdigest.dev/mcp"
bearer_token_env_var = "LINKDIGEST_API_KEY"
```

**Gemini CLI**

```
gemini mcp add -s user --transport http \
  --header "Authorization: Bearer ld_live_..." \
  linkdigest https://linkdigest.dev/mcp
```

In `~/.gemini/settings.json` the key is `httpUrl` (there, `url` means the older SSE transport).

**VS Code** — `.vscode/mcp.json`

```json
{
  "servers": {
    "linkdigest": {
      "type": "http",
      "url": "https://linkdigest.dev/mcp",
      "headers": { "Authorization": "Bearer ld_live_..." }
    }
  }
}
```

**Cline** — `cline_mcp_settings.json` (MCP Servers → Configure). Name the transport: without `type`, Cline assumes the older SSE one.

```json
{
  "mcpServers": {
    "linkdigest": {
      "type": "streamableHttp",
      "url": "https://linkdigest.dev/mcp",
      "headers": { "Authorization": "Bearer ld_live_..." }
    }
  }
}
```

**Kiro** (`.kiro/settings/mcp.json`) and **Trae** (Settings → MCP → Add → Create Manually) take the same block as
Cursor above: `url` and `headers` under `mcpServers`.

**Windsurf** — open the MCP config file from Cascade's MCP settings and add the server with `serverUrl`:

```json
{
  "mcpServers": {
    "linkdigest": {
      "serverUrl": "https://linkdigest.dev/mcp",
      "headers": { "Authorization": "Bearer ld_live_..." }
    }
  }
}
```

**Cherry Studio** — Settings → MCP → MCP Servers → Add → Import from JSON, with the Cline block above
(`"type": "streamableHttp"`).

These were read from each client's own documentation on 2026-11-19
([Codex](https://github.com/openai/codex/blob/main/codex-rs/cli/src/mcp_cmd.rs),
[Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/mcp-server.md),
[VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration),
[Cline](https://docs.cline.bot/mcp/configuring-mcp-servers),
[Kiro](https://kiro.dev/docs/mcp/configuration/),
[Trae](https://docs.trae.ai/ide/add-mcp-servers),
[Windsurf](https://docs.devin.ai/windsurf/plugins/cascade/mcp)); the Gemini CLI and Claude Code commands were also
checked against the installed tools' `--help`. Clients change these formats: if one of them refuses the block,
the mcp-remote form below works in any client that can start a command.

**stdio-only clients** — through [mcp-remote](https://github.com/geelen/mcp-remote) (Node.js):

```json
{
  "mcpServers": {
    "linkdigest": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://linkdigest.dev/mcp", "--header", "Authorization:${AUTH_HEADER}"],
      "env": { "AUTH_HEADER": "Bearer ld_live_..." }
    }
  }
}
```

or through the Python server, published on PyPI as [`linkdigest-mcp`](https://pypi.org/project/linkdigest-mcp/)
(each release there carries a build attestation; needs uv):

```json
{
  "mcpServers": {
    "linkdigest": {
      "command": "uvx",
      "args": ["linkdigest-mcp"],
      "env": { "LINKDIGEST_API_KEY": "ld_live_..." }
    }
  }
}
```

A key is issued at [linkdigest.dev/app/keys](https://linkdigest.dev/signin?ref=github-mcp&next=/app/keys).
An AI agent with no key can also get one itself, with nothing to copy: `POST https://linkdigest.dev/api/v1/device/code`,
show the person the 6-digit code to approve at [linkdigest.dev/device](https://linkdigest.dev/device), then poll
`POST /api/v1/device/token` for the key (steps and a script in [llms-install.md](llms-install.md)).
5 free credits to start, once per account, no card. A post is one credit; video adds one per
started minute; a viral breakdown or a translation adds one each. Then $5 once for 250 credits
(Alipay accepted, settled as ¥36) or $9 a month for 500 (card).

## Agent skills (OpenClaw, Hermes, Claude Code, Cursor and others)

54 ready-made skills live in [`skills/`](skills). Each is one job, a `SKILL.md` plus one script that uses only the Python standard library. The single-link readers (marked ★) work **without a key for a first look**: no `LINKDIGEST_API_KEY` gives a summary, up to 2 a day per address; with a key (5 free credits on sign-up, no card) they return the full transcript and per-image text.

| Skill | Job |
| --- | --- |
| `bilibili-video-to-text` | B站视频总结 / 转文字: a Bilibili video (BV link or b23.tv) as a timed transcript, on-screen text and key points |
| `kuaishou-video-to-text` | 快手视频转文字 / 文案提取: a Kuaishou video (v.kuaishou.com share link or short-video page) as a timed transcript, on-screen text, key points and likes / views / comments |
| `bilibili-subtitle-text` | B站字幕提取: a Bilibili video's spoken words only (uploader subtitles or speech recognition), timed sentence by sentence, 1 credit per 2 minutes |
| `bilibili-video-summary` | B站视频总结: a summary and key points of a Bilibili video, each point with the quote it rests on |
| `bilibili-course-notes` ★ | B站网课笔记: a lecture or a whole 分P course as Markdown notes — timed outline, key points with quotes, `[mm:ss]` transcript, one file per part |
| `video-to-mindmap` | 视频转思维导图: a long video's timed outline as markmap Markdown (branches with start–end times) |
| `creator-knowledge-base` | 博主视频转 AI 知识库: one creator's Douyin, Bilibili or Xiaohongshu videos as a folder of Markdown files with times and source links, ready for NotebookLM, Dify, Obsidian or your own RAG; no video downloads, no Whisper |
| `douyin-batch-to-text` | 抖音批量视频转文字: a batch of Douyin links (one creator's series) read at once, one Markdown file per video plus an index table; speech-only read by default |
| `xiaohongshu-batch-export` | 小红书笔记批量导出: a batch of Xiaohongshu notes as Markdown files — body, the words in every image (OCR), video transcript, hot comments — plus an index table |
| `douyin-video-to-text` ★ | 抖音视频转文字: a Douyin video's spoken words, on-screen text, chapters |
| `douyin-creator-card` | 抖音博主主页信息: a Douyin creator's public profile from the app's profile share link (name, bio, follower / like / post counts, 抖音号, IP location) and the list of their posts, most liked first |
| `douyin-video-summary` ★ | 抖音视频总结: what a Douyin video says, as a paragraph and key points, each with the line of speech (and its time) it rests on |
| `douyin-subtitle-text` | 抖音字幕提取 / 口播文案: only the spoken words of a Douyin video, timed sentence by sentence; the cheapest read (speech only) |
| `video-to-notes` ★ | 视频转笔记: a knowledge video (Douyin, Bilibili, Xiaohongshu, YouTube, TikTok) as study notes — points with quotes and times, the figures and terms to check, the steps it gives; one creator's many videos into notes plus an index |
| `douyin-search-to-text` | 抖音搜索转文字: search Douyin by topic, then read the videos you pick |
| `bilibili-search-to-text` | B站搜索转文字: search Bilibili by topic, read the videos you pick as timed transcripts (speech only by default), and compare them on one page with checked quotes |
| `douyin-open-cli-companion` | 抖音官方 CLI 搭档: with Douyin's official douyin-open-cli, add SRT subtitles with timestamps, a comparison page and other platforms |
| `creator-benchmark-report` | 对标账号报告: 3+ videos or posts by one creator (Douyin, Xiaohongshu, TikTok, YouTube, Lemon8) → one report on what they make, how they open, why the standouts worked and a playbook, every quote checked |
| `duibiao-zhanghao-fenxi` | 对标账号分析 · creator study in one request: a Douyin or Xiaohongshu creator's home page → their posts listed (free) and as many as you choose read → one report (hooks, structures, cadence, top performers and why, quotes checked), the credit cost said before it starts (`POST /api/v1/creator-study`) |
| `douyin-video-screening` | 对标筛选 · 一眼问 (decide): a batch of Douyin (or other) video links and a few typed questions (yes/no, a 1–5 score, a choice), answered per video from its opening 120 s with sound, each answer with a probability; then filter and sort (e.g. face on camera + subtitles, by hook score) to pick the few to read in full. 1 credit a link (`POST /api/v1/decide`) |
| `tiktok-shop-competitor-analysis` | TikTok Shop competitor analysis: 3+ TikTok videos by one competitor → one creator report on what they post, how their videos open, their formats and a playbook, every quote checked (reads the videos, not shop sales) |
| `douyin-live-comments` | 抖音直播评论分析: the user records a Douyin live room's comments in their own Chrome with the extension (0.7.0+), words and times only, no usernames; LinkDigest turns them into what viewers talked about and asked, each point quoting a comment. The agent cannot record; it reads the report the user copies from the console |
| `xiaohongshu-douyin-last-30-days` | 近30天小红书 / 抖音讨论总结: what both apps posted about a topic in the last 30 days (window adjustable) — the newest posts read, ranked by likes / comments / saves, as an evidence pack for the agent's brief. Finds a handful of posts, not a census |
| `xiaohongshu-note-summary` ★ | 小红书笔记总结: what one note says, as a paragraph and points, each point traced to the picture or the line it comes from. Reads the text in every image and a video note's speech |
| `xiaohongshu-note-to-text` ★ | 小红书笔记转文字: a Xiaohongshu note, the text in every image, caption, stats |
| `xiaohongshu-search-to-text` | Search Xiaohongshu (RedNote) by topic, then read the notes you pick |
| `xiaohongshu-consumer-insight` | One Xiaohongshu note as consumer insight: audience, selling points, objections, purchase intent, each with a checked quote |
| `xiaohongshu-douyin-compare` | 2–10 Xiaohongshu / Douyin / TikTok / YouTube links compared on one page |
| `xiaohongshu-daily-draft` | A daily brief for one niche plus a ready-to-post draft by email; never touches or posts to your account |
| `tiktok-transcript` ★ | A TikTok video's transcript with timestamps and captions |
| `instagram-to-text` | An Instagram reel or post as transcript, on-screen text and caption |
| `weibo-to-text` ★ | 微博转文字: a Weibo post's text, image text, video transcript and top comments |
| `toutiao-to-text` ★ | 今日头条转文字: a Toutiao article's full text and image text, or a video's timed transcript |
| `twitter-to-text` ★ | 推特转文字: an X / Twitter post's whole text, its thread and replies, the words in every photo, a video post's timed transcript, X Articles in full, and an account's profile with its newest posts |
| `x-daily-digest` | 推特日报: the X accounts on your own list, read once a day; every new post in full with its time, counts and link in one Markdown file, ready for your AI to write the digest from |
| `video-to-article` ★ | 视频转文章: reads a video (transcript, on-screen text, checked key points), then writes a 公众号 / 小红书 / blog article from that only |
| `video-transcript-translate` | 视频逐字稿翻译: a video's timed transcript plus a full translation (抖音 / 小红书 / B站 → English, YouTube / TikTok → 中文) |
| `podcast-to-text` | 播客转文字: a 小宇宙 or Apple Podcasts episode as a timed transcript with show notes |
| [`quote-check`](skills/quote-check) | 总结附原话，逐字核对: every point of a summary carries a quote, and a script looks each quote up in the source, character by character: heading, date and time when it is there, the closest passage when it is not. Runs on your machine, no network, no key |
| `long-video-transcript` ★ | 长视频转文字: lectures and replays up to 2 h, 1 credit per 2 minutes |
| `linkdigest-xhs-note-ocr` ★ | Xiaohongshu image notes, with the text inside every image |
| `linkdigest-video-transcript` ★ | Douyin / Xiaohongshu video to transcript and on-screen text |
| `linkdigest-wechat-article-reader` ★ | WeChat 公众号 articles: full text and every image's text |
| `wechat-article-search` | 公众号文章搜索: search WeChat Official Account articles by topic (short mp.weixin.qq.com/s/ links), then read the ones you pick as full text with every image's text |
| `linkdigest-youtube-summary` ★ | YouTube summary and timed transcript, translated to Chinese on request |
| `linkdigest-xiaohongshu-douyin-reader` ★ | Read Xiaohongshu / Douyin posts in English |
| `linkdigest-viral-breakdown` ★ | How a viral post is built, with quotes checked against the source |
| `linkdigest-script-rewrite` ★ | Extract a reference video's script and structure, then write your own |
| `hongguo-drama-research` | Hongguo (红果) short-drama rankings: the top N dramas' scores, heat, tags and viewer reviews, compared with quotes |
| `viral-video-remake` | Read a viral video, then write a brief that borrows its structure (not its content) for the video skill you use (HyperFrames, huashu-art-motion…) |
| `remake-reference` | 同款参考 / remake reference: one 抖音, 小红书, B站, TikTok or YouTube link → `reference/REFERENCE.md` + `reference.json` (hook, timed beats with their script lines, on-screen text and shots, title formula, template) and ready prompts for HyperFrames, Hypit and OpenMotion |
| `linkdigest` | The general one: any social link or web page that returns nothing useful when fetched |
| `xiaohongshu-pain-point-radar` | 痛点雷达: a category on Xiaohongshu + Douyin → pain points, needs and blockers counted per post by code (N/M), search demand from Baidu/Taobao/Bing suggestions, and gaps nobody answers; quotes checked word for word |
| `overseas-pain-points` | 出海痛点: the same for overseas buyers on YouTube + TikTok, report in Chinese with the English originals |

**Remake reference** (2026-12-15). Video skills such as HyperFrames, Hypit and OpenMotion build from a reference, but a 抖音, 小红书 or B站 link is an app shell to them. `remake-reference` reads the link (speech, on-screen text, shots) with the breakdown and writes the reference down, every line copied from the read and sorted into its beat; no video or image from the post is downloaded or stored. A real run on 2026-12-15, a 1:56 Douyin vlog, cost 4 credits (3 for the read, 1 for the breakdown):

```bash
python3 skills/remake-reference/scripts/linkdigest.py "https://www.douyin.com/video/7263763690623618365" --breakdown --format json --max-credits 5 > post.json
python3 skills/remake-reference/scripts/reference.py post.json --topic "a rainy night with a delivery rider"
# wrote reference/REFERENCE.md and reference/reference.json (10 beats, 36 script lines)
```

An excerpt of the `reference/REFERENCE.md` it wrote:

```markdown
## Hook (first 3 s)

- Said `0:00`: “只因多看了一眼前面的货车，我便多问了自己两个问题。”
- On screen `0:00`: “旅行途中66种人间百态 / 一直在努力”
- Visual `0:00`: Two men in black tank tops stand smiling in a truck yard with red trucks behind them.
- Why it works: 以“多看一眼”和“两个问题”制造悬念，激发观众对后续内容的好奇心。

## Beats

### 1. 0:00–0:09 引入悬念

- Script `0:03`: 今天这趟大西北旅程要开一千公里。
- On screen `0:05`: 要开1,000公里
- On screen `0:08`: 一眼望去全是大货车
…
### Hypit

/hypit Make a 9:16 video of about 115 seconds on my topic: a rainy night with a delivery rider. Use reference/REFERENCE.md as the template brief: keep its hook mechanism, beat order and rough timing. There is no reference video file, and none of the original's lines, footage or images may be used. Show me the script first.
```

**Pain-Point Radar** (2026-11-07) is one REST call: `POST https://linkdigest.dev/api/v1/radar` with `{"topic": "robot vacuum", "market": "global"}` (or `"cn"` for Xiaohongshu + Douyin), then poll `GET /api/v1/radar/{id}`; a 12-post run is ~41–47 credits and takes 10–20 minutes. Public examples, each dated with its read: [国内品类](https://linkdigest.dev/zh/tongdian-leida?ref=github-mcp) · [出海品类](https://linkdigest.dev/zh/chuhai-tongdian?ref=github-mcp).

```bash
# Any agent the skills CLI supports (Claude Code, Cursor, Codex, OpenClaw, Trae, Qwen Code, ...)
npx skills add jcaiagent7143-ui/linkdigest-mcp --skill xiaohongshu-note-to-text

# Hermes Agent
hermes skills install jcaiagent7143-ui/linkdigest-mcp/skills/xiaohongshu-note-to-text
hermes skills install clawhub/linkdigest-xhs-note-ocr   # or from ClawHub

# OpenClaw (ClawHub)
clawhub install jackchew7143/linkdigest-xhs-note-ocr
```

## The tool

`digest_url(url, format, job_id, translate_to, breakdown, ask, partial_ok, depth)` — only `url` is required.

| Argument | Notes |
|---|---|
| `url` | The post URL, including any share tokens. |
| `format` | `markdown` (default, best for reading) or `json` (structured). |
| `job_id` | Collect a digest already running. Pass this instead of `url` — re-sending the url would start the work again. |
| `breakdown` | `true` adds a viral breakdown (爆款拆解): the hook in its first seconds, the structure as timed beats, the title formula, cover text, call to action, audience and a reusable template. Quotes are checked word for word against the post; engagement and hashtags come from the platform. +1 credit. |
| `translate_to` | An ISO 639-1 code (`en`, `ja`, `zh-CN`): adds a translation beside the original, and writes the breakdown in that language. +1 credit. |
| `ask` | A question to answer from the post ("what products and prices does it recommend?", "does the speaker say X?"). The answer comes with the quotes it rests on, each checked word for word against the post; `found` is false when the post does not say, and nothing is invented. +1 credit. |
| `partial_ok` | `true` reads the opening minutes the budget affords instead of refusing a long video. |

You do not call it yourself. The tool description tells the agent to reach for it
whenever it meets a social link it cannot read, so it happens mid-task without
being asked.

A long video may not finish inside one call. When that happens the result names a
job id; call the tool again with that `job_id` and no `url` to collect it.

## Search: a topic in, posts out

`search_links(query, platform, limit, digest)` finds posts on a topic, so an agent can start from a
question instead of a link.

| Argument | Notes |
|---|---|
| `query` | The topic, in any language. Chinese words find the most on Xiaohongshu and Douyin. |
| `platform` | `xiaohongshu`, `douyin`, `youtube`, `x` or `web`. |
| `limit` | 1 to 10 links (default 5). |
| `digest` | `true` also reads the results as one batch and writes a comparison over them; collect it with `compare_links` and the `batch_id`. |

```
search_links(query="京都 住宿 攻略", platform="xiaohongshu", limit=5)
→ 1. [2025-09-30] 🇯🇵京都赏枫全攻略（含住宿推荐 — https://www.xiaohongshu.com/explore/… — 住进京都老街，每天被枫叶和古都晨光唤醒…
  2. …
  This search: 4 credits.
```

Pass any link it returns to `digest_url` exactly as returned.

A search that finds posts costs 4 credits on Xiaohongshu and Douyin and 1 elsewhere. **A search that
finds nothing is free.**

What it searches is the public web's index of each platform, not the platform's own logged-in search:
no login, no session, no cookie of yours or ours. That index is a subset of the platform. The example
above returned five on-topic notes in 3.3 s (2026-11-19); a narrow topic can return nothing, and the
answer then says so, charges nothing, and for Xiaohongshu hands back the same search as an address to
open in your own browser, where the [extension](https://linkdigest.dev/extension?ref=github-mcp) reads the page you see.
Results are filtered to post links `digest_url` can read and to posts that mention the topic.

## Topic Pulse (近期热议): what a topic's last 30 days look like

Added 2026-11-27. One topic and a window of 1 to 90 days (default 30) in, one cited brief out. It is a
REST endpoint, not an MCP tool: the tool list above is unchanged.

```bash
curl -s https://linkdigest.dev/api/v1/pulse \
  -H "Authorization: Bearer $LINKDIGEST_API_KEY" -H "Content-Type: application/json" \
  -d '{"topic": "Claude Code", "days": 30, "sources": ["xiaohongshu", "douyin", "hackernews"], "size": "quick", "language": "en"}'
# → 202 with "pulse_id", "estimate" (the credits it will cost) and "poll" (the address to collect it from).
# GET the "poll" address with the same header until it stops answering 202; add ?format=md for Markdown.
```

What it does, in order:

1. Searches Xiaohongshu and Douyin for the topic and keeps only posts from inside the window. A post's
   date is read from its id before any credit is spent, so an old post is never read. Hacker News
   stories come from its official public API, free.
2. Reads the newest 6 / 12 / 24 posts in full (`size` quick / standard / deep): the text in every image,
   the speech of every video, the top comments.
3. Ranks every item in code, not by a model: engagement on a fixed log scale per source, freshness, and
   how much of the topic the post carries. Posts about the same story are merged.
4. Writes a brief in which every point cites its posts with word-for-word quotes, and code checks each
   quote against the text that was read. A coverage table says what each source returned; a source
   that failed is said to have failed, never to be quiet.

| | |
|---|---|
| Price | The sum of its parts, said as `estimate` before it runs: 4 credits per social search that finds posts, each post at its normal price (capped at 5), the brief 1 credit plus 1 per started 10 items. About 22 (quick), 35 (standard), 60 (deep) on the two apps, one more with Hacker News; cached posts are free. |
| Time | Roughly 2 to 5 minutes with Xiaohongshu or Douyin; a Hacker News-only run took 31 s and 2 credits (2026-11-27). |
| Fewer than 3 items in the window | No brief is written and the brief is not charged. |
| Not searched yet | Reddit, X and YouTube. |
| Never | A login, a cookie, or a crawl of a whole platform. |

From an agent, the [`xiaohongshu-douyin-last-30-days`](skills/xiaohongshu-douyin-last-30-days) skill
calls it with `--brief`. In the console it is the 近期热议 page: <https://linkdigest.dev/app/pulse>.
Full reference: <https://linkdigest.dev/docs?ref=github-mcp#pulse>.

## The other tools

| Tool | What it does |
|---|---|
| `compare_links(urls)` | Reads 1 to 20 links as one batch and writes one comparison over them: the themes, hooks and claims they share, the objections readers raise and the gaps none of them cover, every example naming the link it came from. Call again with `batch_id` to collect. Each link at its usual price, plus 1 credit per 10 links. |
| `list_batches()` | The account's last batches, newest first, including the ones the browser extension started from your own Xiaohongshu or Douyin tab. Starts nothing, costs nothing. |
| `check_balance()` | Credits left, what each kind of read costs, and where to buy more. Without a key it returns the prices. |

## Features: what comes back

`platform`, `author`, `title`, `posted_at`, `caption`, `transcript` (`{t, text}`),
`ocr_text`, `on_screen` (`{t, text}`), `images` (`{description, ocr}`), `key_points`, `stats`
(likes, comments, saves, shares, plays), `tags`, `raw_markdown`, `source_url`, `transcript_source`,
`degraded` — plus `breakdown` and `translation` when asked for.

Two are worth knowing about:

- **`transcript_source`** — `native_captions`, `asr`, `gemini_video` or `none`. Captions the
  platform already published are exact; speech recognition is not. `gemini_video`
  means a YouTube video without captions was watched by Gemini, which wrote the
  transcript and its times. Treating them
  identically eventually quotes a mis-heard number back at someone as fact.
- **`degraded`** — what did not fully work, in plain words. A complete read can carry a
  note here too, so a non-empty list does not by itself mean that something is missing:
  read the line.

## Platforms

Checked against real posts, not documentation.

| Platform | Status |
|---|---|
| Xiaohongshu 小红书 | Works — image notes and video notes, no login needed |
| Douyin 抖音 | Works — public video posts and image notes (图文), with no login; a post that cannot be read is not charged |
| Weibo 微博 | Works (since 2026-11-01) — text, photos, video, counts, top comments, with no login; posts only followers can see are refused, not charged |
| WeChat 公众号 articles | Works — the full article, every image read |
| Bilibili | Works (since 2026-10-24) — public videos and b23.tv short links, with no login; a video that cannot be read is not charged |
| Hongguo 红果短剧 | Works (since 2026-11-15) — a drama page (`hongguoduanju.com/detail?series_id=…`): synopsis, tags, episodes, score and raters, likes, saves, heat, rank and the top viewer reviews. Episode players are read with the browser extension in your own browser. What is winning: [English](https://linkdigest.dev/hongguo-short-drama-trends?ref=github-mcp) · [中文](https://linkdigest.dev/zh/hongguo-duanju-ticai?ref=github-mcp) |
| Toutiao 今日头条 | Works (since 2026-11-20) — articles (`toutiao.com/article/<id>/`) and videos (`/video/<id>/`), with no login: title, publisher, date, the full text and every image for an article; a timed transcript for a video. `/group/` and `/item/` share links work too. 微头条 (`/w/`), columns and live pages are not read, not charged |
| 小宇宙 / Apple Podcasts | Works (since 2026-10-29) — episode transcripts |
| TikTok | Works — videos, short links too |
| YouTube | Works — native captions where published, otherwise a watched transcript |
| X | Works — a post whole, with the rest of its thread and the first replies; articles whole; video posts in full. An account's address (`x.com/<name>`) gives its newest posts |
| Instagram | Works (since 2026-10-24) — public reels and photo posts (a carousel reads its first slide) |
| Web pages / articles | Works — readable article text, title, author, date |
| Kuaishou 快手 | Works (since 2026-12-05) — videos (transcript, on-screen text, counts) and, since 2026-12-08, image posts (图集) |
| **Zhihu** | **Not read yet** |
| **Facebook** | **Not supported.** Serves no post content to logged-out requests |

The rows that do not work are listed on purpose. Finding out after you have wired
something in is worse than knowing now.

## How long it takes

Measured, not estimated:

- Already-digested link: about **1 second** — anything anyone has run before is
  cached, and cached links are free
- A new link, the middle one of real reads (30 days to 2026-12-25): Xiaohongshu **20 s**,
  YouTube **22 s**, WeChat articles **25 s**, Bilibili **37 s**, Douyin **44 s**. Longer videos take longer

## Notes

- Speech to text, measured letter by letter against the subtitles creators print on their own
  videos: Douyin 96.3%, Xiaohongshu 96.6%, Bilibili 95.3% the same (2026-12-26;
  [how it was measured](https://linkdigest.dev/zh/douyin-zhuanwenzi-zhunquelv?ref=github-mcp), in Chinese).
- `transcript` is `[{t, text, approx}]`, one sentence each, `t` the second it starts. In a full
  read of a video that prints subtitles 88% of the lines are within one second and 98% within two
  (341 lines of open Douyin videos, 2026-12-26); `approx: true` marks an estimate. For an `.srt`
  file a cue starts at its sentence's `t` and ends at the next one's. `on_screen` carries
  approximate times.
- Media is never stored or served. It is processed in a temporary directory
  deleted before the request returns; only the text digest is kept.
- A blocked or removed post returns an error, not a description of the error page.

## Python SDK and command line

In [`python/`](python/): MIT, Python 3.10+, standard library only.

```bash
pip install linkdigest-mcp          # PyPI; or from this repo: pip install "git+https://github.com/jcaiagent7143-ui/linkdigest-mcp#subdirectory=python"
export LINKDIGEST_API_KEY=ld_live_...
linkdigest "https://v.douyin.com/VeXgdE_QwTE" --breakdown       # Markdown to stdout
linkdigest capture ./video.mp4 --url "<link>"              # a video you already have: sound + frames extracted here, never uploaded
```

```python
from linkdigest import LinkDigest

d = LinkDigest().digest("https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share", translate_to="en")
print(d.title, d.credits, d.cached)
print(d.markdown)
```

Long jobs are collected for you (`GET /api/v1/digest/{jobId}?wait=20`); errors are typed
(`PaymentRequiredError` carries `buy_url`). Examples — Dify, OpenAPI import for Coze-style
platforms, Feishu Bitable, links to CSV — are in [`examples/`](examples/) (Chinese).

## LangChain

`LinkDigestTool` is a LangChain tool (`digest_url`): the model passes a link, and gets the post back as
markdown — transcript with times, on-screen text, key points, a Coverage line. Through a ToolCall the full
JSON is on the ToolMessage as `artifact`. A 402 (out of credits) comes back as a sentence with the pay link,
and a long read still running comes back as a job id the model collects on its next call.

```python
# pip install "linkdigest-mcp[langchain]" langchain
from langchain.agents import create_agent
from linkdigest.integrations.langchain import LinkDigestTool

agent = create_agent("anthropic:claude-sonnet-5-5", tools=[LinkDigestTool(max_credits=10)])
agent.invoke({"messages": [{"role": "user", "content": "What does this video sell? https://v.douyin.com/VeXgdE_QwTE"}]})
```

`LinkDigestTool(output="json")` gives the model compact JSON instead. Example: [`examples/python/langchain_agent.py`](examples/python/langchain_agent.py).

## LlamaIndex

`LinkDigestReader` turns links into LlamaIndex `Document`s: the markdown as text, and flat metadata
(`platform`, `title`, `author`, `source_url`, `posted_at`, `credits`, `coverage_*`) that any vector store
accepts. A link that cannot be read is logged and skipped (`errors="raise"` to stop instead).

```python
# pip install "linkdigest-mcp[llamaindex]" llama-index
from llama_index.core import VectorStoreIndex
from linkdigest.integrations.llamaindex import LinkDigestReader

docs = LinkDigestReader(depth="script").load_data(["https://v.douyin.com/VeXgdE_QwTE", "https://www.bilibili.com/video/BV1pGWT6DEg6"])
VectorStoreIndex.from_documents(docs).as_query_engine().query("What do these videos have in common?")
```

`depth="script"` reads the speech only, the cheapest read. Example: [`examples/python/llamaindex_reader.py`](examples/python/llamaindex_reader.py).

## Already using Firecrawl? Change the base URL

`POST https://linkdigest.dev/v1/scrape` and `/v2/scrape` answer in Firecrawl's shape (`{"success": true, "data": {"markdown": "...", "metadata": {...}}}`), so a tool that already calls Firecrawl's `scrape` reads Xiaohongshu, Douyin and Bilibili links by changing two settings: the base URL and the key.

```python
from firecrawl import Firecrawl

fc = Firecrawl(api_key="ld_live_...", api_url="https://linkdigest.dev")
doc = fc.scrape("https://www.bilibili.com/video/BV1pGWT6DEg6", formats=["markdown"])
print(doc.metadata.title, len(doc.markdown))
```

Run on 2026-11-26 with `firecrawl-py` 4.57.0, `@mendable/firecrawl-js` 4.54.0, LangChain's `FireCrawlLoader` and LlamaIndex's `FireCrawlWebReader` (both with `api_url="https://linkdigest.dev", mode="scrape"`). It is the same read as `POST /api/v1/digest`: the same key, credits and refusals.

What it is not: Markdown only (ask for `html`, `links` or `screenshot` and `data.warning` names what was left out), and scrape only (no crawl, map, search or batch). A first read of a video can outlast one request; the call then answers 408 with `code: "SCRAPE_TIMEOUT"` and a `poll_url`, and the same request sent again collects the read and is billed once. [The four snippets and what came back](https://linkdigest.dev/blog/firecrawl-sdk-xiaohongshu-douyin-bilibili?ref=github-mcp).

## Link parsing (offline, free, no key)

`linkdigest.links` finds the real link in pasted share text and names the post it points to — platform,
post id and the post's clean address — with no API key and no network. `resolve()` also follows a short
link (v.douyin.com, xhslink.com, b23.tv, t.co, vt.tiktok.com …) by reading its redirects, nothing else:
no page body, no cookies, at most 5 hops, an honest User-Agent.

```python
from linkdigest.links import extract_url, identify, resolve

text = "7.32 复制打开抖音，看看【…的作品】 https://v.douyin.com/G8Oggg_IXMA/ E@u.Ib 复制此链接"
extract_url(text)                     # 'https://v.douyin.com/G8Oggg_IXMA/'
identify("https://m.bilibili.com/video/BV1stVH66E6G?p=2&share_source=copy").canonical_url  # '…/BV1stVH66E6G/?p=2'
resolve(text).post_id                 # '7680883233307342947' (one redirect read)
```

Command line: `linkdigest-links "<share text>"` prints JSON (`--offline` skips the redirect). Douyin,
Xiaohongshu (xsec_token kept literally), Bilibili, Weibo (mid → bid), YouTube, TikTok, X, Instagram,
Kuaishou, WeChat articles and podcast episodes. The same rules as the free parser at
[linkdigest.dev/zh/lianjie-jiexi](https://linkdigest.dev/zh/lianjie-jiexi?ref=github-mcp). `pip install linkdigest-mcp` (0.2.5 or later).

## Dify

The same tool as a Dify plugin lives in [`dify/`](dify/) — source, manifest and privacy policy. Install it from the Dify Marketplace and paste your API key into the provider credential.

## Also available

A REST API (`POST https://linkdigest.dev/api/v1/digest`), a web app, and Apify
Store actors for bulk runs. See [linkdigest.dev](https://linkdigest.dev/?ref=github-mcp).

## License

MIT — see [LICENSE](LICENSE). Changes are listed in [CHANGELOG.md](CHANGELOG.md).
