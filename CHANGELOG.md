# Changelog

Dates are when the change reached this repository. The hosted service at
linkdigest.dev changes independently; its prices are in the README.

## 2027-01-01 — Hermes Agent and FastGPT

- `hermes/`: a portable plugin for Hermes Agent (Agent Plugins v1): the hosted MCP server with its sign-in, and one skill. Configuration and text only.
- The plugin for FastGPT has its own repository: [fastgpt-plugin-linkdigest](https://github.com/jcaiagent7143-ui/fastgpt-plugin-linkdigest).

## 2026-12-31 — What a transcript is today

- Both READMEs and 17 skills: a transcript comes one sentence per line with the second it starts (`{t, text, approx}`), and how to make an `.srt` from it.
- README: the measured read times of the last 30 days, the accuracy of the speech text per platform, X posts whole with their thread, replies, articles and account pages, and what came in December.

## 2026-12-31 — skill x-daily-digest 1.0.2: a full key is said at once

- `scripts/x_daily.py`: when the key has reached its own monthly limit before the run begins, the run ends at once with exit code 4 and says so. It used to ask again until its time was over.

## 2026-12-31 — skill x-daily-digest 1.0.1: in English too

- `scripts/x_daily.py --lang en`: every heading, message and help line in English. The posts stay as they were written.
- `skills/x-daily-digest/README.md`: what the skill does, how to set it up, its options, its rules and its cost, in English.
- A key that reached its own monthly limit is named as that, and no longer as missing credits. A post that the list shows only in part is marked.
- The first run is made with `--new` as well, so the next morning does not bring the same posts again (`SKILL.md`).
- `tests/test_x_daily.py`: with `--lang en` no Chinese character is left in the file, in any message or in `--help`.

## 2026-12-31 — skill x-daily-digest: your own list of X accounts, read once a day

- `skills/x-daily-digest`: a list of accounts goes in, one Markdown file comes out with every post of the last 24 hours in
  full, its time, counts and link; `--new` goes on where the last run ended, and what a run could not read is still owed.
  `SKILL.md` says how to write the day's report from that file. One credit an account and run; an account that cannot be read costs nothing.
- `skills/twitter-to-text` 1.1.0: says what an X link gives since today: the author's thread, replies, X Articles in full,
  and an account's page. The script is unchanged.
- `tests/test_x_daily.py`: the program against a small server on 127.0.0.1, no key and no network.
- Both READMEs list it (54 skills). No server, tool, SDK or plugin code change; no new package version.

## 2026-12-31 — DeepSeek Harness plugin 1.1.0: sign in once, no key to copy

- `github:jcaiagent7143-ui/linkdigest-mcp` in DeepSeek Harness (dsh) now registers LinkDigest with the app's own MCP
  manager. The plugin page shows Connect LinkDigest: sign in and approve in the browser, and the app keeps the sign-in.
  With `LINKDIGEST_API_KEY` in the environment that key is used, as before, and no sign-in is asked for.
- The plugin page has a title, an icon, and a short guide in Chinese and English (`dsh/`, `locale/`).
- `engines.dsh` stands where the app reads it: 0.2.3 or later. Older versions connect by hand with a key.
- By hand (Connectors → Add MCP server) the address for a sign-in is `https://linkdigest.dev/mcp/oauth`, Authentication OAuth.
- `tests/test_dsh_plugin.py`: the plugin's calls against a stand-in for the app, and the package as npm would pack it.
- No server, tool, SDK or skill change.

## 2026-12-25 — README.zh-CN.md starts with one way in

- 「第一次用，照这三步」: try a link with nothing installed, get a key, paste one address. Then 「装之前常问的」: what happens
  when a platform changes, how to check a read, what a failed read costs, what is kept.
- Prices: ¥36 first, by Alipay or WeChat Pay; ¥9.9 by Alipay. Usual waits are the medians of the 30 days to 2026-12-25.
- No server, tool, SDK or plugin code change; no new package version.

## 2026-12-25 — tests: every published script, with a key and without one

- `tests/test_skill_scripts.py` runs before a skill goes out: every script uses only names it defines, every script a
  `SKILL.md` names is there, each one answers `--help` and an empty call, and the shared client goes through every
  answer the API can give, with a key and without one (free look, long reads, refusals, options, sign-in, saved key,
  exit codes). A small server on 127.0.0.1 stands in for linkdigest.dev: no key, no network, about six seconds.
  Suggested in issue #2.
- Length limits in the skills and README.zh-CN.md follow the service: a video over 10 minutes (30 on Dev) is read
  transcript-first by itself, up to 60 minutes with the free credits and 2 hours with bought credits or Dev. A batch
  holds 50 links with bought credits or Dev.
- All tests: `python3 -m unittest discover -s tests`. No server, tool, SDK or plugin code change; no new package version.

## 2026-12-25 — skill: quote-check (总结附原话，逐字核对)

- New skill `skills/quote-check`: every point of a summary carries a quote in 「」, and `scripts/check_quotes.py`
  looks each quote up in the source text, character by character. Found: heading, date and time. Not found: the
  closest passage. Exit code 0 when every quote is found, 1 when one is not, 2 when there is nothing to check.
- Punctuation, spaces, line breaks and time marks do not count; numbers are compared whole (3.5% is not 35%, 30 is
  not 30%), a quote may not cut a word or a number in half, and a quote shortened with …… passes when its parts stand
  in the source in that order. Reads `.md`, `.txt`, `.srt` and `.vtt`. In LinkDigest's own Markdown only the post's
  words count, not the key points or the outline.
- Python 3.8+, standard library only, no network and no key. Tests: `python3 -m unittest discover -s tests`.
- Real run 2026-12-25: a summary of 90 videos, 41 quotes, 41 found, 0.1 s.
- Asked for by a reader on devs.you: https://devs.you/posts/2136296955711246337
- Both READMEs list it (52 skills). No server, tool, SDK or plugin code change; no new package version.

## 2026-12-22 — docs: DeepSeek Harness

- Both READMEs show how to use LinkDigest in DeepSeek Harness: one sentence that needs nothing installed
  (`https://linkdigest.dev/read/<link>`), the Connectors form, and this repo as a plugin (`cordis.patch.yml`).
- No server, tool, SDK or plugin code change; no new package version.

## 2026-12-17 — skill: douyin-video-screening (对标筛选 · 一眼问)

- New skill `skills/douyin-video-screening`: `scripts/decide.py` sends a batch of links (up to 50) and up to 10 typed
  questions (yes_no, score, choice) to `POST /api/v1/decide`, collects `GET /api/v1/decide/{decide_id}?wait=20`, prints
  a Markdown table (answer + probability per question), and filters / sorts with `--keep face=yes,subs=yes --sort hook`.
  `--preset screen` holds the five screening questions of linkdigest.dev/zh/decide (ad or selling, face on camera,
  3-second hook 1–5, format, line-by-line subtitles). `--check` asks `GET /api/v1/usage` (0 credits). Standard library,
  with certifi as a fallback CA bundle when the local one cannot verify (verification is never switched off).
- Real run 2026-12-17: 2 public Douyin videos, `--preset screen`, 2/2 answered, 2 credits, 20 s.
- Both READMEs list it (51 skills; they said 50). No server, tool, SDK or plugin code change; no new package version.

## 2026-12-15 — skill: remake-reference

- New skill `skills/remake-reference`: one Douyin, Xiaohongshu, Bilibili, TikTok or YouTube link is read with the
  breakdown, then `scripts/reference.py` writes `reference/REFERENCE.md` and `reference/reference.json`
  (`schema: linkdigest.remake-reference/1`): the hook (first 3 s), each timed beat with the script lines, on-screen
  text and shot descriptions that fall inside it, the full script, title formula, cover text, call to action and the
  creator's template, plus hand-off prompts for HyperFrames, Hypit and OpenMotion. Every line is copied from the read;
  no video or image is downloaded or stored. Standard library only.
- Both READMEs list it (50 skills; they said 48) and show a real run: a 1:56 Douyin vlog, 4 credits.
- No server, tool, SDK or plugin code change; no new package version.

## 2026-12-15 — docs: device login for agents; not_served carries a free sample

- The hosted service has had device login since 2026-12-11 (RFC 8628 style): an agent with no key calls
  `POST /api/v1/device/code`, the person approves a 6-digit code at linkdigest.dev/device, and
  `POST /api/v1/device/token` hands the agent its key once. `llms-install.md`, both READMEs and the PyPI README say so.
- Since 2026-12-15 a `not_served` answer (422: the platform declined that one post, e.g. a Douyin video that plays only in its own app)
  carries `sample_url`, a post of the same platform already read (0 credits), plus `sample_note` / `sample_note_zh`.
  In the week before, 8 accounts' agents had used one removed Douyin video as their first test link.
  `js/README.md` names `body.sample_url` on `UnreadableLinkError`.
- No server, tool, SDK or plugin code change; no new package version.

## 2026-12-09 — 1.0.14: SDK 0.2.6, the PyPI page's example runs as written

- `python/README.md` (the PyPI page): the SDK and CLI examples used `https://v.douyin.com/xxxx/` and
  `https://xhslink.com/o/xxxx`, which the service refuses before reading (400 `placeholder_link`). They now read
  `https://v.douyin.com/VeXgdE_QwTE`, a real 抖音 post cached on the service: 0 credits, checked with a key that day.
  `breakdown=True` is named as an option that spends credits instead of being in the copy-paste line.
- Key links in the READMEs, the Dify plugin's READMEs, the Claude plugin's key prompt, `llms-install.md` and the
  Python examples carry a `ref` (`github-mcp`, `github-mcp-zh`, `github-js`, `dify`, `claude-plugin`, `llms-install`,
  `examples`), so a sign-up from each shows where it came from. No code change besides the version.

## 2026-11-20 — 1.0.13: the registry description names Toutiao and Weibo

- `server.json`: "Read Douyin, RedNote, Bilibili, Toutiao, Weibo, YouTube, TikTok as text; search RedNote and Douyin"
  (98 characters; the registry allows 100). Both platforms have been read by the hosted service for a while
  (Weibo since 2026-11-01, Toutiao since 2026-11-20). No server, tool or SDK change.

## 2026-11-20 — Toutiao (今日头条) is a supported platform

- The hosted service reads Toutiao articles and videos since 2026-11-20: a browser read of `toutiao.com/article/<id>/`
  and `/video/<id>/`, no login. A `/group/` or `/item/` share link is read through its article address, because
  Toutiao's robots.txt disallows the share forms; the result says which address was read. 微头条 (`/w/`), columns and
  live pages are not read. Measured that day: a plain request to an article address answered 72,914 bytes with no
  visible text; the read returned the full article with 6 images, and a 4:15 video's transcript in 40 timed segments.
- README (English and 中文): the platform rows, and a new skill `skills/toutiao-to-text` (今日头条转文字). The skills
  count in the README said 25; there are 30.
- No change to the MCP server, its tools or the SDK.

## 2026-11-19 — 1.0.12: search and the other tools are documented

- README (English and 中文): `search_links` (a topic in, posts out, on xiaohongshu, douyin, youtube, x and the web;
  4 credits on Xiaohongshu and Douyin when it finds posts, 1 elsewhere, nothing found is free), `compare_links`,
  `list_batches` and `check_balance`. The server has had these tools for weeks; the README described only
  `digest_url`. The search example is a live run of 2026-11-19 (five on-topic notes in 3.3 s).
- `server.json`: the registry description now names search and Bilibili ("Search Xiaohongshu and Douyin; read
  Douyin, RedNote, Bilibili, TikTok, YouTube, X links as text"); the PyPI package entry points at 0.2.5, the
  version that has been on PyPI since 2026-11-09. No SDK or server change, no release.
- Install: Codex CLI, Gemini CLI, VS Code, Cline, Kiro, Windsurf (and Trae and Cherry Studio in the English README), each read
  from the client's own documentation on 2026-11-19. Codex CLI connected 149 times in the week before with no instructions here.

## 2026-11-11 — examples: bili2notes (Bilibili video → Markdown notes)

- `examples/bilibili/bili2notes.py`: a single-file, standard-library CLI. A Bilibili link (BV id, b23.tv, `?p=N`, or a
  whole share text) becomes a Markdown note with the timed `outline` (returned for long videos since 2026-11-10), key
  points with their checked quotes, and the transcript with `[mm:ss]`. `--parts 1-10` reads a multi-part video's parts
  through the batch endpoint from the `parts` list the API returns, printing each part's length and the credits it will
  cost first and starting only on a yes (`--yes` for scripts). Without a key it prints the free summary. 23 offline
  tests; run live on 2026-11-11 against a cached link (0 credits). No SDK or server change, no release.

## 2026-11-09 — 1.0.11: LangChain tool, LlamaIndex reader, link parser (Python SDK 0.2.5)

- `linkdigest.integrations.langchain.LinkDigestTool` (`pip install "linkdigest-mcp[langchain]"`): a
  LangChain tool named `digest_url` taking `url`, `depth`, `translate_to` or `job_id`. The model gets the
  digest's markdown (or compact JSON with `output="json"`); a ToolCall also carries the full JSON as the
  ToolMessage `artifact`. Out of credits (402) and removed or private posts (422) come back as a sentence
  for the model to pass on, with the pay link when there is one; a read still running after `max_wait`
  comes back as a job id to collect on the next call. `max_credits` is set on the tool, never by the model.
- `linkdigest.integrations.llamaindex.LinkDigestReader` (`pip install "linkdigest-mcp[llamaindex]"`): one
  LlamaIndex `Document` per link, id `linkdigest:<source_url>`, with flat metadata (`platform`, `title`,
  `author`, `source_url`, `posted_at`, `transcript_source`, `credits`, `cached`, `coverage_*`) that vector
  stores accept; credits and cache flags are kept out of embeddings and prompts. A link that cannot be read
  is logged and skipped (`errors="raise"` stops instead); out of credits, a bad key or a rate limit stops
  the load.
- Both extras are optional: the base SDK still has no dependencies. The tool passes LangChain's standard
  tool tests (`langchain-tests` ToolsUnitTests and ToolsIntegrationTests, `tests/test_langchain_standard.py`).
  Tested against langchain-core 0.3 and 1.7, llama-index-core 0.10 and 0.14, and run live on 2026-11-09 against a cached Douyin link (0 credits).
  Examples: `examples/python/langchain_agent.py`, `examples/python/llamaindex_reader.py`.
- `linkdigest.links` (standard library only, no key): `extract_url(text)` pulls the link out of pasted share
  text (Douyin, Xiaohongshu, Bilibili, Kuaishou, Weibo, WeChat; CJK punctuation stripped, a sentence with a dot
  is not a host); `identify(url)` names the platform, post id and the post's clean address offline (Douyin
  video/note/modal_id, Xiaohongshu explore/discovery/login-wrapped with xsec_token kept literally, Bilibili BV/av
  + part, Weibo mid → bid, YouTube, TikTok, X, Instagram, Kuaishou, WeChat, 小宇宙/Apple episodes);
  `resolve(text_or_url)` follows short links by their redirects only (HEAD, then GET; body never read; no
  cookies; at most 5 hops; a hop off the known platforms is reported, not requested). CLI: `linkdigest-links`.
  Same cases as the site's free parser (/zh/lianjie-jiexi) and the engine's resolver; run live on 2026-11-09
  against v.douyin.com, xhslink.com (HEAD 404 → GET 302) and b23.tv.
- Fix: the stdio server (`linkdigest-mcp`) listed the hosted server's five tools but refused every call
  except `digest_url` with "unknown tool", so `compare_links`, `search_links`, `check_balance` and
  `list_batches` could not be used from a stdio client. Every tool call is now forwarded and the hosted server
  judges the name, so a tool added there works without an upgrade. The offline fallback copy in `tool.py`
  now holds all five tools as the server lists them (it held `digest_url` alone, without `insight`). Run live
  on 2026-11-09: `check_balance` and `list_batches` answered through the stdio server.

## 2026-11-07 — 1.0.10: silent videos are read through their pictures

- Python SDK 0.2.4: `linkdigest capture <file>` no longer refuses a video without a sound
  track ("has no sound track … cannot be read"). Stock, screen and robot footage is often
  silent; the site takes a sound part with every capture, so silence of the clip's length is
  sent (8 kbps, a few KB) and the frames are read. The result says no speech was heard; the
  CLI says so on stderr and in `--dry-run --json` (`"silent": true`). A file with neither sound
  nor readable pictures is still refused before anything is sent. The site's upload page and
  the hosted engine changed the same day: a silent clip read through its pictures is billed
  like any other read.

## 2026-10-24 — 1.0.9: `linkdigest capture <file>`

- Python SDK 0.2.3 (0.2.2 took the poll's 202 "still running" for a refusal; found by sending a real clip): `linkdigest capture ./video.mp4 --url "<link>"` reads a video you already
  have — the route for a Douyin post its player will not serve (save it in the app: 分享 →
  保存本地). The sound (16 kHz mono MP3) and up to 36 frames are extracted on your machine with
  ffmpeg and sent to `POST /api/v1/capture`; the video itself is never uploaded. `--dry-run`
  shows what would be sent without a key or a charge; `-o post.md`, `--json`. The command
  existed only in the private repository until now, so the docs' install line could not be
  followed by anyone else.

## 2026-10-08 — 1.0.6: on PyPI

- `pip install linkdigest-mcp` — the SDK, the `linkdigest` CLI and the `linkdigest-mcp` stdio server are published to PyPI by the release workflow through a trusted publisher (no API token). Same attested build as the GitHub release.

## 2026-10-07 — skills: keyless first look, task-named skills

- Every skill script works without `LINKDIGEST_API_KEY`: it uses the site's own free look (one summary a day per visitor) and says how to get the full output.
- Four skills named for the job rather than the brand: `xiaohongshu-note-to-text`, `douyin-video-to-text`, `tiktok-transcript`, `long-video-transcript`.

## 2026-10-06 — 1.0.5

- Python SDK 0.2.0: `depth="transcript"` (CLI `--depth transcript`) reads a long video in full
  as a transcript at 1 credit per 2 minutes. The bundled `digest_url` tool copy matches the
  hosted server again (it gained `depth`).
- Releases are now built by GitHub Actions and carry a signed build provenance attestation:
  `gh attestation verify <file> --repo jcaiagent7143-ui/linkdigest-mcp`.
- `plugins/linkdigest/`: a Claude plugin (hosted MCP server + three skills).

## 2026-10-06 — agent skills

- Seven agent skills in `skills/`, each one job with a standard-library script:
  Xiaohongshu note OCR, Douyin/Xiaohongshu video transcript, WeChat article reader,
  YouTube summary, an English Xiaohongshu/Douyin reader, viral breakdown, script rewrite.
  Installable with `npx skills add`, Hermes (`hermes skills install`) and ClawHub.
- The script accepts `--depth transcript` (long videos, 1 credit per 2 minutes) and names the
  skill it runs from in its User-Agent.

## 2026-10-05 — 1.0.4

- Registry entry (`server.json` 1.0.4) links this repository.
- `digest_url` now has a `title` and MCP annotations (`readOnlyHint: true`, `openWorldHint: true`),
  and `url` is no longer required by the schema: collecting a running job sends `job_id` alone.
  The bundled copy in `python/src/linkdigest/tool.py` matches the hosted tool again.
- README: what is open source here and what is the hosted service.

## 2026-10-04

- **Python package (`python/`, 0.1.0, MIT):** a zero-dependency SDK (`LinkDigest().digest(url)`),
  a `linkdigest` command line, and `linkdigest-mcp`, a stdio MCP server that forwards to the
  hosted endpoint for clients that only run local servers. Installed from this repository with
  `git+https://…#subdirectory=python`; it is not on PyPI.
- **Chinese README** (`README.zh-CN.md`) with prices in yuan and configs for Cherry Studio,
  通义灵码, Trae, Cursor, Claude Code and the ModelScope MCP plaza.
- **Examples** (`examples/`): Dify, OpenAPI import for Coze-style platforms, Feishu Bitable,
  and links to CSV.
- Docs: transcripts from speech recognition are per ~170 s segment, `on_screen` carries
  approximate times, `transcript_source` can be `gemini_video`, and `degraded` also carries
  route notes on complete digests.

## 2026-10-03

- Current pricing: 5 free credits once per account, 1 credit per started video minute.
- `breakdown` (viral breakdown, 爆款拆解), `translate_to` and `partial_ok` in the tool table.
- `server.json` 1.0.3 in the official MCP registry; Dify plugin source 0.1.3.

## 2026-09-06

- LICENSE file (MIT).

## 2026-09-05

- Dify plugin source (`dify/`).
- Cursor plugin (`.cursor-plugin/`, `mcp.json`, `skills/`) and DeepSeek Harness plugin metadata.

## 2026-09-04

- First release: the hosted MCP server's README, install commands and the `linkdigest` skill.
