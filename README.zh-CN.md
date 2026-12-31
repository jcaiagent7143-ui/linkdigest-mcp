# LinkDigest：小红书 MCP / 小红书 API、抖音视频转文字、B站字幕提取、公众号链接读取（MCP 服务器 + API）

[![jcaiagent7143-ui/linkdigest-mcp MCP server](https://glama.ai/mcp/servers/jcaiagent7143-ui/linkdigest-mcp/badges/score.svg)](https://glama.ai/mcp/servers/jcaiagent7143-ui/linkdigest-mcp)

[English](README.md) · 简体中文

**一个托管的 MCP 服务器和 REST API：把小红书、抖音、B站、公众号、微博的链接读成 AI Agent 能用的文本**——逐字稿、视频画面里的字（带大致时间）、每张图的描述和图上文字（OCR）、正文、要点和互动数据。快手、今日头条、小宇宙 / Apple 播客、TikTok、YouTube、X、Instagram 也能读。读取在 [linkdigest.dev](https://linkdigest.dev/?ref=github-mcp) 的服务器上完成，**不需要你的平台账号或 Cookie**，本地不用装 ffmpeg、浏览器或语音识别。

*本仓库由 LinkDigest 发布和维护：SDK、命令行、技能和示例是 MIT 开源；API 背后的读取引擎不开源，读取按积分计费（新账号送积分，任何人读过的链接再读 0 积分）。* 官网 [linkdigest.dev/zh](https://linkdigest.dev/zh?ref=github) · [文档](https://linkdigest.dev/zh/docs?ref=github-mcp) · [价格](https://linkdigest.dev/pricing?ref=github-mcp) · [AI 助手接入步骤（WorkBuddy、Trae、Claude、Cursor、Dify、n8n）](https://linkdigest.dev/zh/ai-agent?ref=github-mcp)

## 第一次用，照这三步

**1. 先试一条，什么都不装。** 打开 [linkdigest.dev/zh](https://linkdigest.dev/zh?ref=github-mcp)，贴一条抖音、小红书或 B站的链接，6 分钟以内的视频整条给全文，不用注册。想在终端里试，原样复制这一行（这条已经读过，不要 Key，约 1 秒返回）：

```bash
curl -sL "https://linkdigest.dev/read/https://v.douyin.com/VeXgdE_QwTE"
```

**2. 让 Claude Code 或 Codex 读抖音视频：接一次，不用 Key。** 在终端粘贴对应的命令，浏览器会打开登录页，点一次「同意」就接好。没有账号会自动建一个，注册送 5 积分，不用绑卡。

```bash
# Claude Code
claude mcp add --scope user --transport http linkdigest https://linkdigest.dev/mcp/oauth
claude mcp login linkdigest

# Codex
codex mcp add linkdigest --url https://linkdigest.dev/mcp/oauth
```

Claude Code 提示没有 `mcp login` 这个命令时，打开 `claude`，输入 `/mcp`，选 linkdigest，再选 Authenticate。

**用 DeepSeek Harness（大肥鱼）的话是一个插件，也不用 Key。** 装上后，在插件页点「连接 LinkDigest」，浏览器里登录并同意一次：

```bash
dsh plugin --profile web add github:jcaiagent7143-ui/linkdigest-mcp
```

不用命令行也行：「插件」页 →「添加插件」→「安装第三方插件」，「包名或地址」填 `github:jcaiagent7143-ui/linkdigest-mcp`。

**3. 别的客户端，把这一段粘进它的 MCP 设置。** 先在 [linkdigest.dev/app/keys](https://linkdigest.dev/signin?ref=github-mcp-zh&next=/app/keys) 创建一个 Key，替换进去。Cursor、Cherry Studio、Trae 等支持远程 MCP 的客户端都这样填，本地不用装任何东西：

```json
{
  "mcpServers": {
    "linkdigest": {
      "type": "streamable_http",
      "url": "https://linkdigest.dev/mcp",
      "headers": { "Authorization": "Bearer <LINKDIGEST_API_KEY>" }
    }
  }
}
```

接好以后，把链接发给它，加一句「读一下这条，列出要点，每条带原话」。

**用 ChatGPT 的话不用 Key**：LinkDigest 在 ChatGPT 的插件目录里。[打开插件页](https://chatgpt.com/plugins/plugin_asdk_app_6b1897ff631481918f03990cd1b4648c)（或在 ChatGPT 点 Plugins 搜 LinkDigest），点 Connect 登录一次，之后在对话里直接贴链接。[步骤](https://linkdigest.dev/zh/ai-agent/chatgpt?ref=github-mcp)。LinkDigest 是独立产品，不是 OpenAI 的产品。

卡住了，把客户端名字、配置（去掉 Key）和报错一起贴到 devs.you 的[接入答疑](https://devs.you/posts/2136327371268755458)，开发者会看。另外几种客户端的填法在下面的 [MCP 配置](#mcp-配置)。

## 装之前常问的

- **平台改版了怎么办？** 读取程序在我们的服务器上，每 5 分钟自动检查一次。平台有变化由我们来改，你这边不用更新、不用重装。
- **读得准不准？** 要点都附原话，视频还带时间，点回去就能核对。完整的文字也一起给你。
- **读不出来收费吗？** 不收。会写明原因：链接不完整、内容已删除，还是平台不让外部读取。
- **要不要平台账号？** 不要平台账号，也不要 Cookie，只读公开能看的内容。
- **链接和内容怎么处理？** 视频、图片、声音读完就删，文字结果保留约 30 天。[数据来源](https://linkdigest.dev/zh/shuju-laiyuan?ref=github-mcp) · [隐私](https://linkdigest.dev/zh/privacy?ref=github-mcp)
- **和自己拼一套有什么不同？** 自己做要管浏览器、语音识别、画面识别和每个平台的改版；这里是一个地址，返回的结构各平台都一样。只读几条公开网页，自己写脚本更省事。

## 能读什么

**B站视频 → Markdown 笔记**（带时间的大纲、要点、逐字稿；分P 批量）：单文件命令行小工具 [`examples/bilibili`](examples/bilibili/)。

| 平台 | 贴什么链接 | 读出来什么 |
|---|---|---|
| **小红书** | 笔记链接、`xhslink.com` 分享短链 | 正文、话题、互动数据；每张图的描述和图上文字（OCR）；视频笔记的逐字稿；分享页显示的热门评论 |
| **抖音** | `v.douyin.com` 短链、整段分享口令、`douyin.com/video/…` | 带时间的逐字稿、画面里的字（带大致时间）；图文作品每张图的描述和文字 |
| **B站** | `bilibili.com/video/BV…`（`?p=N` 读第 N P）、`b23.tv` | 带时间的逐字稿和画面文字，不依赖 CC 字幕；标题、UP 主、播放 / 点赞等数据 |
| **公众号** | `mp.weixin.qq.com/s/…` | 正文（保留小标题、列表和链接的 Markdown）、公众号名、发布时间、每张配图的描述和文字 |
| **微博** | 微博正文链接 | 正文、转评赞、配图和视频、话题、分享页显示的热评 |
| **红果短剧** | `hongguoduanju.com/detail?series_id=…` 剧详情页 | 简介、标签、集数、评分和评分人数、点赞、收藏、热度、榜单名次、观众剧评（可做洞察和多部对比）；剧集播放页不由服务器读取，用浏览器插件在你自己的浏览器里读，不扣费。[红果短剧现在什么题材火](https://linkdigest.dev/zh/hongguo-duanju-ticai?ref=github-mcp) |
| **今日头条** | `toutiao.com/article/<编号>/`、`/video/<编号>/`，以及 App 分享的 `/group/`、`/item/` 链接 | 文章：标题、作者、发布日期、正文全文、每张配图的描述和文字；视频：带时间的口播逐字稿和画面文字。分享链接只用来取编号，实际请求文章地址（头条的 robots.txt 不允许访问分享地址）。[今日头条文案提取](https://linkdigest.dev/zh/toutiao-wenan-tiqu?ref=github-mcp) |

不带 Key 时，每个访问者可以读一条没人读过的新链接（预览）。请用 App 里复制的真实分享链接，不要自己编：编出来的编号会被拒绝，并返回一条可以试的 `sample_url`。AI 助手没有 Key 时也可以自己申请：`POST https://linkdigest.dev/api/v1/device/code`，把 6 位验证码给用户，用户在 [linkdigest.dev/device](https://linkdigest.dev/device) 登录并点「确认」，再轮询 `POST /api/v1/device/token` 拿到 Key（步骤和脚本见 [llms-install.md](llms-install.md)）。

五个 MCP 工具：`digest_url`（读一条链接）、`compare_links`（一批链接出一页对比）、`search_links`（按关键词找小红书 / 抖音 / YouTube / X 的帖子和网页）、`check_balance`、`list_batches`。不下载视频，不提供视频文件；私密、已删除、需要登录才能看的内容读不了，读不出不扣积分。数据怎么来的见 [数据来源与合规](https://linkdigest.dev/zh/shuju-laiyuan?ref=github-mcp)。

## 这个仓库里有什么

开源的部分：Python SDK、`linkdigest` 命令行和 `linkdigest-mcp` 本地（stdio）MCP 服务器（[`python/`](python/)，MIT；SDK 里带 LangChain 工具和 LlamaIndex 读取器），
Dify 插件源码（[`dify/`](dify/)），Agent 技能（[`skills/`](skills/)），示例，以及官方 MCP 注册表条目（[`server.json`](server.json)）。
`https://linkdigest.dev/mcp` 和 API 背后的托管服务由 LinkDigest 运营，读取引擎不开源。

| | |
|---|---|
| [MCP 配置](#mcp-配置) | Cherry Studio、通义灵码、Trae、Cursor、Claude Code、魔搭 MCP 广场 |
| [`python/`](python/) | Python SDK、命令行 `linkdigest`、stdio MCP 服务器 `linkdigest-mcp`。MIT，**零依赖**，Python 3.10+ |
| [`docs/`](docs/) | 中文 API 文档，每页一个能直接跑的 Python 程序和它的真实输出：[抖音视频文案提取 API](docs/抖音视频文案提取-API.md)、[B站视频字幕 API](docs/B站视频字幕-API-没有字幕的视频.md)、[小红书笔记内容 API](docs/小红书笔记内容-API-第三方.md)、[公众号文章全文 API](docs/公众号文章全文-API.md) |
| [`examples/`](examples/) | Dify 工作流、OpenAPI 导入（扣子等）、飞书多维表格、批量导出 CSV |
| `skills/`、`mcp.json`、`.cursor-plugin/` | Claude Code / Cursor 插件和技能说明 |
| `cordis.patch.yml`、`package.json` | DeepSeek Harness（dsh）插件 |
| [`dify/`](dify/) | Dify 插件源码 |

## 实测，不是宣传

[2026-11-14 测评](benchmark/)：24 条链接在任何读法运行前按规则抽取（B站热门；抖音、小红书、YouTube 话题搜索，各 6 条），用 4 种读法各读一遍。LinkDigest 23/24 条读到内容（口播 16、画面和图上文字 22、评论 6；一条 3 小时的 YouTube 视频只拿到标题）。Jina Reader 打开 14/24（小红书 0/6），直接抓网页 7/24，`yt-dlp` 12/24，三者都没有拿到口播或画面上的字。抽样、运行、打分脚本和逐条打分在 [`benchmark/`](benchmark/)，可以自己重跑。中文结果页：https://linkdigest.dev/zh/lianjie-duqu-ceping

## MCP 配置

远程 MCP（Streamable HTTP），什么都不用装：

```json
{
  "mcpServers": {
    "linkdigest": {
      "type": "streamable_http",
      "url": "https://linkdigest.dev/mcp",
      "headers": {
        "Authorization": "Bearer <LINKDIGEST_API_KEY>"
      }
    }
  }
}
```

只支持 stdio 的客户端，用 [mcp-remote](https://github.com/geelen/mcp-remote) 转接（需要 Node.js）：

```json
{
  "mcpServers": {
    "linkdigest": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://linkdigest.dev/mcp", "--header", "Authorization:${AUTH_HEADER}"],
      "env": {
        "AUTH_HEADER": "Bearer <LINKDIGEST_API_KEY>"
      }
    }
  }
}
```

把 `<LINKDIGEST_API_KEY>` 换成你自己的 Key（`ld_live_` 开头），在 **https://linkdigest.dev/signin?ref=github-mcp-zh&next=/app/keys** 创建。
（`Authorization:${AUTH_HEADER}` 是 mcp-remote 文档推荐的写法：Cursor、Codex CLI 和 Windows 上的 Claude Desktop 不会转义 `args` 里的空格。）

不带 Key 也能列出工具（`tools/list`），调用时才需要 Key。

### 各客户端怎么填

**DeepSeek Harness（大肥鱼，dsh）**：先试一条，什么都不用装，把这句话发给它。链接是已经读过的示例，不要 Key，不扣积分：

```
打开 https://linkdigest.dev/read/https://v.douyin.com/VeXgdE_QwTE ，告诉我这条抖音视频讲了什么。
```

要它以后每条抖音、小红书、B站链接都能读，接一次就行。两种接法选一种，都是在浏览器里登录，不用复制 Key：

1. 装本仓库这个插件：「插件」页 →「添加插件」→「安装第三方插件」，「包名或地址」填 `github:jcaiagent7143-ui/linkdigest-mcp`；命令行是 `dsh plugin --profile web add github:jcaiagent7143-ui/linkdigest-mcp`。然后在插件页点「连接 LinkDigest」，登录并同意。需要 DeepSeek Harness 0.2.3 或更新的版本。
2. 手动添加：「插件」页 →「实验性插件」里启用「连接器」→「连接器」分组的「+」→「添加 MCP 服务器」。名称填 `linkdigest`，连接方式选 URL，URL 填 `https://linkdigest.dev/mcp/oauth`，认证选「OAuth」，保存后点「连接」。

没有浏览器的服务器上：启动前把 `LINKDIGEST_API_KEY` 设进环境变量，插件就用这个 Key，不再要求登录。

步骤和按钮名取自 DeepSeek Harness 官方仓库（v0.4.0-rc.2，2026-12-31 核对）；它还在开发者预览阶段，界面可能会变。图文步骤和拿 Key 的入口：[让 DeepSeek Harness 看懂抖音、小红书、B站视频](https://linkdigest.dev/zh/ai-agent/deepseek)。LinkDigest 是独立产品，与 DeepSeek 没有合作关系。

**Cherry Studio**：设置 → MCP → MCP 服务器 → 添加 → 从 JSON 导入，粘贴上面第一段。
Cherry Studio 把 `type` 里带 `http` 的识别为 Streamable HTTP（[源码](https://github.com/CherryHQ/cherry-studio/blob/main/src/renderer/types/mcp.ts)）。

**Trae**：MCP → 添加 → 手动添加，粘贴：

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

**Cursor**：同一段写进 `~/.cursor/mcp.json`。或者把本仓库当 Cursor 插件安装（`.cursor-plugin/plugin.json` + `mcp.json` + `skills/`），然后在 shell 里设置 `export LINKDIGEST_API_KEY=ld_live_...`，插件的 `mcp.json` 会读这个变量。

**Claude Code**：

```bash
claude mcp add --transport http linkdigest https://linkdigest.dev/mcp \
  --header "Authorization: Bearer ld_live_..."
```

**Codex CLI**：

```bash
export LINKDIGEST_API_KEY=ld_live_...
codex mcp add linkdigest --url https://linkdigest.dev/mcp --bearer-token-env-var LINKDIGEST_API_KEY
```

写进 `~/.codex/config.toml` 的是：

```toml
[mcp_servers.linkdigest]
url = "https://linkdigest.dev/mcp"
bearer_token_env_var = "LINKDIGEST_API_KEY"
```

**Gemini CLI**：

```bash
gemini mcp add -s user --transport http \
  --header "Authorization: Bearer ld_live_..." \
  linkdigest https://linkdigest.dev/mcp
```

手写 `~/.gemini/settings.json` 时字段名是 `httpUrl`（那里的 `url` 指旧的 SSE）。

**VS Code**：`.vscode/mcp.json`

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

**Cline**：`cline_mcp_settings.json`（MCP Servers → Configure）。要写明传输类型，不写 `type` 时 Cline 会按旧的 SSE 处理：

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

**Kiro**：`.kiro/settings/mcp.json`，和上面 Trae 那段一样（`mcpServers` 下写 `url` 和 `headers`）。

**Windsurf**：在 Cascade 的 MCP 设置里打开 MCP 配置文件，字段名是 `serverUrl`：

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

以上写法在 2026-11-19 对照了各客户端自己的文档（[Codex](https://github.com/openai/codex/blob/main/codex-rs/cli/src/mcp_cmd.rs)、[Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/mcp-server.md)、[VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)、[Cline](https://docs.cline.bot/mcp/configuring-mcp-servers)、[Kiro](https://kiro.dev/docs/mcp/configuration/)、[Windsurf](https://docs.devin.ai/windsurf/plugins/cascade/mcp)），Gemini CLI 和 Claude Code 的命令还对照了本机工具的 `--help`。客户端会改格式：哪个不认，就用上面的 mcp-remote 写法，能启动命令的客户端都能用。

**通义灵码（Qoder CN）**：它的 MCP 文档只给了 SSE 类型的远程示例，Streamable HTTP 加请求头能不能用，我们还没验证过。最稳的是用 stdio：上面的 mcp-remote，或者下面的 `uvx`。

**魔搭 MCP 广场**：已上架 https://modelscope.cn/mcp/servers/JCAI714/linkdigest （托管，可直接部署）。上面两段 JSON 也是魔搭解析的格式（远程 `streamable_http` 和 `npx mcp-remote`）。

### stdio：用 uvx 跑本仓库的 Python 服务器

不想装 Node.js，或者客户端只支持 stdio，用 [`python/`](python/) 里的 `linkdigest-mcp`。它在本地讲 stdio，把调用转发到 `https://linkdigest.dev/mcp`，工具名、参数和说明与远程完全一致：

```json
{
  "mcpServers": {
    "linkdigest": {
      "command": "uvx",
      "args": ["linkdigest-mcp"],
      "env": {
        "LINKDIGEST_API_KEY": "ld_live_..."
      }
    }
  }
}
```

需要 [uv](https://docs.astral.sh/uv/)。这个包已发布到 PyPI：[`linkdigest-mcp`](https://pypi.org/project/linkdigest-mcp/)，由本仓库的 release 工作流构建上传（trusted publisher，带 attestation）。

## Agent 技能（OpenClaw、Hermes、Claude Code、Cursor 等）

[`skills/`](skills) 里有 54 个现成的 Agent Skill，每个只做一件事：一份 `SKILL.md` 加一个只用 Python 标准库的脚本。读单条链接的技能（下表标 ★）没有 `LINKDIGEST_API_KEY` 也能先看摘要，每个地址每天 2 条；有 Key（注册送 5 积分，不用绑卡）给完整逐字稿和逐图文字。

**视频总结 / 视频转文字 skill**

| 技能 | 做什么 |
| --- | --- |
| `bilibili-video-to-text` | B站视频总结 skill：BV 链接或 b23.tv 短链 → 分段带时间的逐字稿、画面上的字、要点 |
| `kuaishou-video-to-text` | 快手视频转文字 / 文案提取：v.kuaishou.com 分享链接或 short-video 页面 → 分段带时间的逐字稿、画面上的字、要点，附点赞、播放、评论、分享数 |
| `bilibili-search-to-text` | B站搜索转文字：按话题搜 B站视频，挑几条读成分段带时间的口播逐字稿（默认只读口播，最省），再写成一页对比，每个例子附核对过的原话 |
| `bilibili-subtitle-text` | B站字幕提取：只读口播（有 UP 主字幕用字幕，没有就语音识别），分段带时间，每 2 分钟 1 积分 |
| `bilibili-video-summary` | B站视频总结：一段话总结 + 几条要点，每条附它依据的原话 |
| `bilibili-course-notes` ★ | B站网课笔记 skill：一节课或整套分P 课程 → Markdown 笔记（带时间的大纲、附原话的要点、`[mm:ss]` 逐字稿，每 P 一个文件） |
| `video-to-mindmap` | 视频转思维导图 skill：长视频的带时间大纲 → markmap 能画的 Markdown（分支标起止时间） |
| `creator-knowledge-base` | 博主视频转知识库 skill：贴一位抖音、B站或小红书博主的主页链接，几百条视频批量转成文字，每条一个 Markdown 文件（带时间和原视频链接），直接放进 NotebookLM、Dify、Obsidian。不用下载视频，不用跑 Whisper |
| `douyin-batch-to-text` | 抖音批量视频转文字 skill：一批抖音链接（一个博主的一整套视频）整批读完，每条一个 Markdown 文件 + 索引表；默认只要口播文案 |
| `xiaohongshu-batch-export` | 小红书笔记批量导出 skill：一批笔记导出成 Markdown——正文、每张图上的字（OCR）、视频逐字稿、热评——附索引表 |
| `douyin-video-to-text` ★ | 抖音文案提取 skill：口播逐字稿、画面字幕、章节、要点、点赞评论数 |
| `douyin-creator-card` | 抖音博主主页信息：主页分享链接 → 粉丝数、获赞、作品数、简介、抖音号、IP 属地，加上 TA 的作品列表（按点赞排，带链接） |
| `douyin-video-summary` ★ | 抖音视频总结：一段话总结 + 几条要点，每条附口播里对应的原话和时间 |
| `douyin-subtitle-text` | 抖音字幕提取 / 口播文案：只读视频里说的话，分段带时间，只读口播所以最省 |
| `video-to-notes` ★ | 视频转笔记：知识类视频（抖音、B站、小红书、YouTube、TikTok）→ 学习笔记（要点附原话和时间、要核对的数字和名词、能照着做的步骤）；一位博主的很多条视频逐条成笔记再汇总目录 |
| `linkdigest-video-transcript` ★ | 抖音 / 小红书 / TikTok / YouTube / B站视频转文字（口播逐字稿 + 画面文字） |
| `linkdigest-youtube-summary` ★ | YouTube 视频总结和带时间戳的逐字稿，可译成中文 |
| `tiktok-transcript` ★ | TikTok 视频逐字稿、画面字幕、要点（英文说明） |
| `long-video-transcript` ★ | 长视频转文字：讲座、课程、直播回放，最长 2 小时，每 2 分钟 1 积分 |
| `podcast-to-text` | 播客转文字：小宇宙、Apple Podcasts 单集 → 带时间的逐字稿、shownotes、要点 |
| [`quote-check`](skills/quote-check) | 总结附原话，逐字核对：每个要点带一句「」里的原话，脚本去原文里逐字查找，对上的给标题、日期和时间，没对上的列出最接近的原文。在本机运行，不联网，不要 Key |

**小红书 skill**

| 技能 | 做什么 |
| --- | --- |
| `xiaohongshu-note-to-text` ★ | 小红书笔记转文字：正文、每张图里的字（OCR）、视频笔记的逐字稿、分享页热评 |
| `linkdigest-xhs-note-ocr` ★ | 小红书图文笔记提取，连图片里的字 |
| `xiaohongshu-search-to-text` | 按话题搜小红书笔记，再把挑中的读成文字 |
| `xiaohongshu-consumer-insight` | 小红书消费者洞察：受众、卖点、顾虑、购买意向，每条附核对过的原话 |
| `xiaohongshu-douyin-compare` | 2–10 条小红书 / 抖音链接写成一页对比：共同主题、钩子、空白 |
| `xiaohongshu-daily-draft` | 赛道日报 + 一篇照着能发的稿，发到邮箱；不碰你的账号，不替你发 |
| `linkdigest-xiaohongshu-douyin-reader` ★ | 用英文读小红书 / 抖音（英文说明） |

**抖音 skill**

| 技能 | 做什么 |
| --- | --- |
| `douyin-search-to-text` | 按关键词搜抖音视频，再把挑中的转成文字 |
| `douyin-open-cli-companion` | 抖音官方 CLI（douyin-open-cli）搭档：带时间轴的 SRT 字幕、多条视频一页对比、小红书 / B站同一话题 |
| `creator-benchmark-report` | 对标账号报告：同一个博主的 3 条以上视频或笔记（抖音、小红书、TikTok、YouTube、Lemon8），出一页报告——常拍什么、开头怎么抓人、哪几条爆了为什么、可以照做的打法，每条附核对过的原话 |
| `duibiao-zhanghao-fenxi` | 对标账号分析：给一个抖音或小红书博主的主页链接，先列出 TA 的作品（不收费），一次读多条，出一份对标报告——开头钩子、常用结构、发布节奏、高赞视频为什么爆，原话逐字核对；开始前先报要花多少积分（`POST /api/v1/creator-study`） |
| `douyin-video-screening` | 对标筛选 · 一眼问：一批抖音（或其他平台）视频链接 + 几个问题（是/否、1–5 分、几选一），模型带声音看每条开头 120 秒，逐条给出带概率的回答，再按条件筛、按分数排（比如露脸 + 有逐句字幕，按钩子分排序），挑出值得完整读的几条；每条链接 1 积分（`POST /api/v1/decide`） |
| `douyin-live-comments` | 抖音直播评论分析：用户在自己的浏览器里用扩展（0.7.0 起）录下直播间滚过的评论，只记文字和时间、不记用户名；录完整理出观众在聊什么、问了什么，每点附原评论。助手自己录不了，读用户从控制台复制来的报告 |
| `xiaohongshu-douyin-last-30-days` | 近30天小红书 / 抖音讨论总结：一个话题最近 30 天（可调）两个平台发了什么，读最新的几条，按赞、评论、收藏排序，给 agent 写简报用。找到的是几条，不是全量 |
| `xiaohongshu-note-summary` ★ | 小红书笔记总结：一篇笔记讲了什么，一段话加几条要点，每条要点标明出自第几张图或哪句原话。读每张图里的字，视频笔记读口播 |
| `linkdigest-viral-breakdown` ★ | 爆款拆解：钩子、结构节拍、标题公式，引用逐字核对原文 |
| `linkdigest-script-rewrite` ★ | 提取对标视频的口播稿和结构，再仿写自己的脚本 |
| `hongguo-drama-research` | 红果短剧 / AI短剧选题：读榜单前 N 部剧的评分、热度、标签和观众剧评，出一页对比（带原话） |
| `viral-video-remake` | 爆款同款视频：读懂对标爆款，写成只借结构的同款脚本说明，交给你装的视频 skill（HyperFrames、huashu-art-motion…）去做 |
| `remake-reference` | 同款参考：一条抖音、小红书、B站、TikTok 或 YouTube 链接 → `reference/REFERENCE.md` + `reference.json`（钩子、带时间的节拍及其口播、屏幕字和镜头、标题公式、模板），附交给 HyperFrames、Hypit、OpenMotion 的现成提示词 |

**同款参考（`remake-reference`，2026-12-15）**：HyperFrames、Hypit、OpenMotion 这类视频 skill 要照着参考做，但抖音、小红书、B站链接它们打不开。这个技能用 LinkDigest 读链接（口播、屏幕字、镜头）并拆解，写成 `reference/REFERENCE.md` 和 `reference/reference.json`：每句口播、每段屏幕字、每个镜头都按时间归进所属节拍，原样来自读取结果；不下载、不保存原帖的视频和图片。2026-12-15 实测一条 1:56 的抖音 vlog，花 4 积分（读取 3，拆解 1）：

```bash
python3 skills/remake-reference/scripts/linkdigest.py "https://www.douyin.com/video/7263763690623618365" --breakdown --format json --max-credits 5 > post.json
python3 skills/remake-reference/scripts/reference.py post.json --topic "外卖骑手的一个雨夜" --lang zh
# wrote reference/REFERENCE.md and reference/reference.json (10 beats, 36 script lines)
```

写出来的 `reference/REFERENCE.md` 节选：

```markdown
## 开头钩子（前 3 秒）

- 说的 `0:00`: “只因多看了一眼前面的货车，我便多问了自己两个问题。”
- 屏幕字 `0:00`: “旅行途中66种人间百态 / 一直在努力”
- 为什么有效: 以“多看一眼”和“两个问题”制造悬念，激发观众对后续内容的好奇心。

## 结构节拍

### 1. 0:00–0:09 引入悬念

- 口播 `0:03`: 今天这趟大西北旅程要开一千公里。
- 屏幕字 `0:05`: 要开1,000公里
…
### OpenMotion

用 OpenMotion 做一条约 115 秒的 9:16 视频，主题：外卖骑手的一个雨夜，结构照 reference/REFERENCE.md（钩子、节拍和时间）。不要用原视频的台词、画面和图片；先给我看分镜。
```

**公众号、微博、Instagram 和通用**

| 技能 | 做什么 |
| --- | --- |
| `linkdigest-wechat-article-reader` ★ | 微信公众号文章提取：全文 Markdown + 每张图的文字 |
| `wechat-article-search` | 公众号文章搜索：按话题搜公众号文章（mp.weixin.qq.com/s/ 短链接），挑几篇读成全文 Markdown，连每张图上的字 |
| `weibo-to-text` ★ | 微博转文字：正文、图上的字、视频逐字稿、前几条热评 |
| `toutiao-to-text` ★ | 今日头条转文字：文章正文和图上的字，视频带时间的口播逐字稿 |
| `twitter-to-text` ★ | 推特转文字：X / Twitter 帖子的全文、长串推文、回复、每张图上的字，视频帖的带时间逐字稿，X 长文章全文，账号主页的资料和最新帖子 |
| `x-daily-digest` | 推特日报：你自己名单上的 X 账号，每天读一遍，最近的新帖全文、时间、数据和原帖链接存成一个 Markdown 文件，交给 AI 写日报。加一个人就写一行 |
| `video-to-article` ★ | 视频转文章：先读视频（逐字稿、画面文字、核对过的要点），再只根据这些写成公众号 / 小红书 / 博客文章 |
| `video-transcript-translate` | 视频逐字稿翻译：带时间的逐字稿 + 整篇译文（抖音 / 小红书 / B站 → 英文，YouTube / TikTok → 中文） |
| `instagram-to-text` | Instagram reel 和帖子转文字（英文说明） |
| `linkdigest` | 通用：任何一条抓不到内容的社交链接或网页 |

**选品和调研**

| 技能 | 做什么 |
| --- | --- |
| `xiaohongshu-pain-point-radar` | 痛点雷达：一个品类在小红书 + 抖音上被抱怨什么、看重什么、搜什么，代码数出每条出现在几篇里（N/M），原话逐字核对，有人搜、没人讲的列成「机会」 |
| `overseas-pain-points` | 出海痛点：同样的事放在 YouTube + TikTok，中文报告，英文原话保留 |
| `tiktok-shop-competitor-analysis` | TikTok Shop 竞品分析（英文说明）：同一个竞品账号的 3 条以上 TikTok 视频 → 一页对标报告（常拍什么、开头怎么抓人、形式、可以照做的打法），每条附核对过的原话；读视频，不读店铺销量 |

**痛点雷达**（2026-11-07）是一次 REST 调用：`POST https://linkdigest.dev/api/v1/radar`，`{"topic": "扫地机器人", "market": "cn"}`（出海用 `"global"`），再轮询 `GET /api/v1/radar/{id}`；速查 12 篇约 41–47 积分，通常 10–20 分钟。每周更新的公开样例：[国内品类库](https://linkdigest.dev/zh/tongdian-leida?ref=github-mcp) · [出海品类库](https://linkdigest.dev/zh/chuhai-tongdian?ref=github-mcp)。

```bash
# skills CLI 支持的 Agent（Claude Code、Cursor、Codex、OpenClaw、Trae 等）
npx skills add jcaiagent7143-ui/linkdigest-mcp --skill linkdigest-xhs-note-ocr

# Hermes Agent
hermes skills install jcaiagent7143-ui/linkdigest-mcp/skills/linkdigest-xhs-note-ocr
hermes skills install clawhub/linkdigest-xhs-note-ocr   # 或从 ClawHub 安装

# OpenClaw（ClawHub）
clawhub install jackchew7143/linkdigest-xhs-note-ocr
```

## 它读得出什么

| 内容 | 拿到什么 |
|---|---|
| **小红书图文** | 每张图的描述和**图上文字（OCR）**——很多笔记的正文是写在图里的；正文、话题标签、点赞 / 评论 / 收藏 / 分享 |
| **小红书视频笔记** | 逐字稿、画面文字 |
| **抖音视频** | **完整逐字稿**（Qwen3-ASR 转写）；**画面里的字带大致时间**（按关键帧取帧，标 ≈，误差几秒）；互动数据 |
| **抖音图文** | 每张图的描述和图上文字 |
| **爆款拆解**（`breakdown: true`，+1 积分） | 开头钩子（说的话、屏幕上的字都逐字引用）、带时间的结构节拍、标题公式、封面文字、行动号召、目标人群、4–8 步可复用模板、二创方向、这次看不到的信息 |
| TikTok、YouTube、X、普通网页 | 逐字稿 / 字幕、画面文字、图片描述、正文 |

爆款拆解里的引用会和原文**逐字核对**，对不上的直接删掉，并在 `missing` 里写明删了几条；点赞、评论和话题标签来自平台数据，不由模型生成。

几个值得留意的地方：

- `transcript` 是 `[{t, text}]`。平台自带字幕（YouTube 等）按句带时间；语音识别的逐字稿（抖音等）目前按段返回：170 秒以内的视频是一整段（`t` 为 0），更长的每 170 秒左右一段。想知道内容大概出现在第几秒，看 `on_screen`（画面文字，按关键帧标 ≈）和拆解里的节拍。
- `transcript_source`：`native_captions`（平台自带字幕，准确）、`asr`（语音识别）、`gemini_video`（没有字幕的 YouTube 视频由 Gemini 看视频写出逐字稿和时间）或 `none`。拿 ASR 的结果去引用数字或人名时，最好说明来源。
- `degraded`：哪里没读全，用一句话写明；也会记下这次是怎么读完整的（比如 read via oEmbed、read by Gemini watching the video directly），所以不为空不一定是没读全。

### 为什么不能自己抓

分享链接带 token（`xsec_token`、`app_code_link`），内容在视频和图片里，不在 HTML 里，服务器返回的是下载 App 的引导页或登录墙：

```
$ curl -sL 'https://xhslink.com/o/1WiQ1QI6Uc0' | grep -o '<title>.*</title>'
<title>小红书 - 你的生活兴趣社区</title>
```

这个标题来自一个 36 KB 的 App 引导页（2026-10-04 复查）。笔记的正文、图片、图里的字都不在里面。

## 工具：`digest_url`

| 参数 | 说明 |
|---|---|
| `url` | 帖子链接，带上分享 token。整段分享文案也行，服务端会从里面取出链接 |
| `format` | `markdown`（默认，适合直接读）或 `json`（结构化） |
| `breakdown` | `true` 时加爆款拆解，+1 积分 |
| `translate_to` | 语言代码，如 `en`、`ja`、`zh-CN`：在原文旁边加译文（原文保留），拆解也用这个语言写，+1 积分 |
| `partial_ok` | `true` 时，视频超出额度或时长上限就读开头能读的部分，而不是拒绝 |
| `job_id` | 取回还在处理的任务，见下 |

工具说明里写了 `breakdown` 的用途，对 agent 说「拆解这条抖音」时它可能会自己带上 `breakdown: true`；没带的话，在提示里直接说「加上 breakdown」。

### 长视频：分两次调用

一次调用大约 20 秒内返回。20 秒内读不完的内容（长视频、图片很多的图文笔记）不会报错，而是返回一个任务号（job id）；agent 隔 15 秒左右再调一次 `digest_url`，**只传 `job_id`、不传 `url`**，就能取回结果。重新发 `url` 会从头再读一遍。

通过平台代理的 MCP（比如魔搭）可能还有平台自己的超时，长视频更要靠这个两步调用。Python SDK 和命令行会自动等待，不需要你处理（见下）。

## 搜索：给一个话题，返回帖子

`search_links(query, platform, limit, digest)` 按话题找帖子，agent 可以从一个问题开始，不需要你先贴链接。

| 参数 | 说明 |
|---|---|
| `query` | 话题，任何语言都行。小红书和抖音上用中文词找到的最多 |
| `platform` | `xiaohongshu`、`douyin`、`youtube`、`x` 或 `web` |
| `limit` | 1 到 10 条链接（默认 5） |
| `digest` | `true` 时把结果当一个批次读完并写一份对比，用 `compare_links` 加 `batch_id` 取回 |

```
search_links(query="京都 住宿 攻略", platform="xiaohongshu", limit=5)
→ 1. [2025-09-30] 🇯🇵京都赏枫全攻略（含住宿推荐 — https://www.xiaohongshu.com/explore/… — 住进京都老街，每天被枫叶和古都晨光唤醒…
  2. …
  This search: 4 credits.
digest_url(url="<其中一条>")
```

找到帖子的搜索：小红书和抖音 4 积分，其他 1 积分。**没找到不扣费。**

它搜的是公开网页对各平台的索引，不是平台自己登录后的搜索：不登录、不用会话、不用你的或我们的 cookie。这个索引只是平台的一部分。上面的例子在 3.3 秒内返回了 5 条切题的笔记（2026-11-19）；话题很窄时可能一条都没有，这时会直接说明、不扣费，小红书还会给出同一个搜索的地址，你在自己的浏览器里打开，用[扩展](https://linkdigest.dev/extension?ref=github-mcp)读你看到的那一页。结果只保留 `digest_url` 读得了的帖子链接，并且帖子里确实提到这个话题。

## 其他工具

| 工具 | 做什么 |
|---|---|
| `compare_links(urls)` | 把 1 到 20 条链接当一个批次读完，写一份对比：共同的主题、开头和说法，读者提出的异议，大家都没讲到的空白，每个例子都注明出自哪条链接。再带 `batch_id` 调一次取回结果。每条链接按原价，另加每 10 条 1 积分 |
| `list_batches()` | 这个账号最近的批次，新的在前，包括浏览器扩展从你自己的小红书或抖音页面发起的。不启动任何任务，不扣费 |
| `check_balance()` | 剩余积分、各种读取的价格、在哪里购买。不带 Key 时只返回价格 |

## Python SDK 和命令行

在 [`python/`](python/)，零依赖（只用标准库），Python 3.10+。

```bash
pip install linkdigest-mcp          # PyPI；或装本仓库：pip install "git+https://github.com/jcaiagent7143-ui/linkdigest-mcp#subdirectory=python"
export LINKDIGEST_API_KEY=ld_live_...
```

```python
from linkdigest import LinkDigest, PaymentRequiredError

ld = LinkDigest()  # 读环境变量 LINKDIGEST_API_KEY

d = ld.digest("https://v.douyin.com/VeXgdE_QwTE", breakdown=True)
print(d.title, d.author, f"{d.credits} 积分", "（缓存，免费）" if d.cached else "")
for seg in d.transcript:            # [{t: 秒, text}]
    print(f"[{seg['t']:>6.1f}s] {seg['text']}")
print(d.breakdown["hook"])          # 爆款拆解的开头钩子
print(d.markdown)                   # 整条内容的 Markdown

# 英文译文 + 只读开头（视频超出时长上限时）
d = ld.digest("https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share", translate_to="en", partial_ok=True)

try:
    ld.digest("https://v.douyin.com/yyyy/", max_credits=3)   # 超过 3 积分就不读，也不扣
except PaymentRequiredError as e:
    print(e.error_code, e.buy_url)  # 付款链接，打开就能付，不用登录
```

- 长视频返回 202 时，SDK 用 `GET /api/v1/digest/{jobId}?wait=20` 自动等结果（默认最多 600 秒，`max_wait=` 可调）。等不到会抛 `JobPendingError`，带 `job_id`，之后用 `ld.collect(job_id)` 取回，不用重新读一遍。
- 错误都有类型：`AuthenticationError`（401）、`PaymentRequiredError`（402，带 `buy_url` / `subscribe_url`）、`UnreadableLinkError`（422，删帖 / 私密 / 需要登录）、`RateLimitError`（429，带 `retry_after`）、`InvalidRequestError`（400）、`ServerError`（5xx）、`NetworkError`。
- `ld.check_key()` 校验 Key，不读链接、不扣积分。
- 走 `HTTPS_PROXY` 等代理环境变量。

命令行：

```bash
linkdigest "https://v.douyin.com/VeXgdE_QwTE"                    # Markdown 输出到 stdout
linkdigest "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share" --breakdown        # 加爆款拆解
linkdigest "<链接>" --translate en --json > post.json      # 完整 JSON
pbpaste | linkdigest -                                     # 直接粘贴整段分享文案
linkdigest --job <job_id>                                  # 取回还在处理的任务
linkdigest --check-key                                     # 校验 Key
```

花了几个积分、是否命中缓存打印在 stderr，stdout 只有内容，方便接管道。退出码：0 成功，1 出错，2 用法错误或没有 Key，3 积分不够（会打印付款链接），4 等待超时（会打印 job id）。

批量处理一列链接并导出 CSV（Excel / WPS 直接打开）：[`examples/python/links_to_csv.py`](examples/python/links_to_csv.py)。

## LangChain

`LinkDigestTool` 是一个 LangChain 工具（`digest_url`）：模型传入链接，拿回这条内容的 Markdown——带时间的逐字稿、画面文字、要点和 Coverage（读到了多少）。通过 ToolCall 调用时，完整 JSON 在 ToolMessage 的 `artifact` 里。积分不够（402）会变成一句带付款链接的话交给模型；长视频没读完会返回 job id，模型下一次调用时取回，不会重复扣费。

```python
# pip install "linkdigest-mcp[langchain]" langchain
from langchain.agents import create_agent
from linkdigest.integrations.langchain import LinkDigestTool

agent = create_agent("anthropic:claude-sonnet-5-5", tools=[LinkDigestTool(max_credits=10)])
agent.invoke({"messages": [{"role": "user", "content": "这条视频卖的是什么？https://v.douyin.com/VeXgdE_QwTE"}]})
```

`LinkDigestTool(output="json")` 改为给模型精简的 JSON。示例：[`examples/python/langchain_agent.py`](examples/python/langchain_agent.py)。

## LlamaIndex

`LinkDigestReader` 把链接变成 LlamaIndex 的 `Document`：正文是 Markdown，metadata 是扁平字段（`platform`、`title`、`author`、`source_url`、`posted_at`、`credits`、`coverage_*`），任何向量库都能直接存。读不了的链接记一条日志后跳过（`errors="raise"` 则直接报错）。

```python
# pip install "linkdigest-mcp[llamaindex]" llama-index
from llama_index.core import VectorStoreIndex
from linkdigest.integrations.llamaindex import LinkDigestReader

docs = LinkDigestReader(depth="script").load_data(["https://v.douyin.com/VeXgdE_QwTE", "https://www.bilibili.com/video/BV1pGWT6DEg6"])
VectorStoreIndex.from_documents(docs).as_query_engine().query("这些视频有什么共同点？")
```

`depth="script"` 只读口播，最便宜。示例：[`examples/python/llamaindex_reader.py`](examples/python/llamaindex_reader.py)。

## 链接解析（离线、免费、不要 Key）

`linkdigest.links` 从粘贴的分享文字里找出真正的链接，并说出它指向哪一条帖子：平台、帖子 ID、干净的帖子地址。不要 API Key，不联网。`resolve()` 还会跟随短链接（v.douyin.com、xhslink.com、b23.tv、t.co、vt.tiktok.com……），只读跳转：不读页面内容、不带 cookie、最多 5 跳、User-Agent 如实写明身份。

```python
from linkdigest.links import extract_url, identify, resolve

text = "7.32 复制打开抖音，看看【…的作品】 https://v.douyin.com/G8Oggg_IXMA/ E@u.Ib 复制此链接"
extract_url(text)                     # 'https://v.douyin.com/G8Oggg_IXMA/'
identify("https://m.bilibili.com/video/BV1stVH66E6G?p=2&share_source=copy").canonical_url  # '…/BV1stVH66E6G/?p=2'
resolve(text).post_id                 # '7680883233307342947'（只读了一次跳转）
```

命令行：`linkdigest-links "<分享文字>"` 输出 JSON（`--offline` 不跟随跳转）。支持抖音、小红书（xsec_token 原样保留）、B站、微博（mid 转 bid）、YouTube、TikTok、X、Instagram、快手、公众号文章和播客单集。规则和免费的[链接解析页](https://linkdigest.dev/zh/lianjie-jiexi?ref=github-mcp)一致。`pip install linkdigest-mcp`（0.2.5 及以上）。

## 价格

按工作量计费，不按链接数（以 [linkdigest.dev/pricing](https://linkdigest.dev/pricing?ref=github-mcp) 为准）：

- 注册送 **5 积分**，一次性，不按月补，不用绑卡
- 一条图文或短帖 **1 积分**；前 6 张图包含在内，之后每多 6 张图 +1
- 视频：每开始的 1 分钟 **+1**（1 分钟的视频共 2 积分）
- 爆款拆解 **+1**，翻译 **+1**
- **任何人读过的链接再读免费**；读不出内容不收费；超过 `max_credits` 或时长上限被拒绝时也不扣

| 例子 | 积分 | 按加量包折算 |
|---|---|---|
| 一篇文章或一条短帖 | 1 | ≈ ¥0.14 |
| 12 张图的小红书笔记 | 2 | ≈ ¥0.29 |
| 3 分钟的抖音视频 | 4 | ≈ ¥0.58 |
| 3 分钟的抖音视频 + 爆款拆解 | 5 | ≈ ¥0.72 |

充值：

- **¥36 = 250 积分**，**支付宝或微信支付**（也可以刷卡，$5），一次付清，不订阅，不过期。折合约 ¥0.144 / 积分
- **¥9.9 = 50 积分**，**支付宝**（也可以刷卡，$1.50），一次付清，不订阅，不过期
- **Dev 月付 $9 = 每月 500 积分**，仅支持银行卡

时长上限：声音和画面一起读的完整档，单条最长 10 分钟（Dev 30 分钟）；更长的视频自动换成长视频档（全程逐字稿加少量截帧），免费积分最长 60 分钟，买过积分包或 Dev 最长 2 小时。再长的会被拒绝且不扣积分，带 `partial_ok: true` 就先读开头。积分用完时，接口返回 402，里面有不用登录就能打开的付款链接。

## 平台支持

逐条用真实链接验证过，不是照文档写的。

| 平台 | 状态 |
|---|---|
| 小红书 | 支持：图文笔记和视频笔记，不需要登录 |
| 抖音 | 支持：视频和图文 |
| TikTok | 支持：短链可直接用；高峰时平台会限流 |
| YouTube | 支持：有字幕用字幕，没有就由模型看视频转写 |
| X | 支持：带视频或图片的帖子；长文（Articles）只能读到首图 |
| B站（哔哩哔哩） | 支持：`bilibili.com/video/BV…`、`b23.tv` 短链；带时间的逐字稿和画面文字，不依赖 CC 字幕 |
| 微博 | 支持：正文、转评赞、画面文字和分享页显示的热评 |
| 红果短剧 | 支持（2026-11-15 起）：剧详情页；剧集播放页不读（robots.txt 不允许），给出浏览器插件的读法，不扣费 |
| 今日头条 | 支持（2026-11-20 起）：文章和视频，不用登录；微头条（`/w/`）、专栏、直播页不读，不扣费 |
| 快手 | 支持（2026-12-05 起）：视频（逐字稿、画面文字、互动数据）；2026-12-08 起图集也能读 |
| 公众号文章 | 支持：`mp.weixin.qq.com/s/…` 短链接（长链接 `?__biz=…` 常被微信要求验证） |
| 小宇宙 / Apple 播客 | 支持：单集链接（不是节目主页），带时间的逐字稿 |
| Instagram | 支持：reel 和图片帖子（多图帖读第一张） |
| 普通网页 / 文章 | 支持：正文、标题、作者、日期 |
| **知乎** | **暂不支持** |
| **Facebook** | **不支持**：未登录的请求拿不到帖子内容 |

不能下载无水印视频，也不提供视频文件：这个服务只返回文本。

## 速度

用户真实读取的中位数，最近 30 天，截至 2026-12-25：

| 平台 | 一般要等 |
|---|---|
| 小红书 | 20 秒 |
| YouTube | 22 秒 |
| 公众号 | 25 秒 |
| B站 | 37 秒 |
| 抖音 | 44 秒 |

视频越长，等得越久。任何人读过的链接约 1 秒返回，免费。

## 隐私

- 视频和图片只在临时目录里处理，**请求返回前删除，不存储、不提供下载**；保存的是文本结果（缓存最长约 30 天，所以同一链接再读免费）。详见 [linkdigest.dev/privacy](https://linkdigest.dev/privacy?ref=github-mcp)。
- 不需要你的抖音、小红书账号或 Cookie，不会用你的账号去请求平台。
- SDK、命令行和 stdio 服务器只连 `linkdigest.dev`（或你用 `LINKDIGEST_BASE_URL` / `LINKDIGEST_MCP_URL` 指定的地址），不打印 Key。

从中国大陆访问：API 和 MCP 都在 `linkdigest.dev` 这一个域名下（CloudFront）。2026-10-03 用 Globalping 的中国大陆探针测试，`/mcp` 15/15 连通，中位约 0.75 秒（[测量结果](https://api.globalping.io/v1/measurements/2lwssBlFwFu2K3gBp00021FVv)）。

## 其他接入方式

- **REST API**：`POST https://linkdigest.dev/api/v1/digest`；批量 `POST /api/v1/digest/batch`（买过积分包一次最多 100 条，免费账户 10 条，可带签名 webhook）。中文文档：[linkdigest.dev/zh/docs](https://linkdigest.dev/zh/docs?ref=github-mcp)。按平台看：[抖音](docs/抖音视频文案提取-API.md)、[B站](docs/B站视频字幕-API-没有字幕的视频.md)、[小红书](docs/小红书笔记内容-API-第三方.md)、[公众号](docs/公众号文章全文-API.md)
- **OpenAPI**：[linkdigest.dev/openapi.json](https://linkdigest.dev/openapi.json?ref=github-mcp)，扣子这类平台可以直接导入成插件，见 [`examples/openapi-import/`](examples/openapi-import/)
- **Dify**：插件市场里的 LinkDigest 插件，见 [`examples/dify/`](examples/dify/)
- **飞书多维表格**：字段捷径已提交飞书审核（2026-10-03），还没有上架；在那之前的做法见 [`examples/feishu-bitable/`](examples/feishu-bitable/)

## 开发

```bash
cd python
uv venv && uv pip install -e . pytest      # 或 python -m venv .venv && pip install -e . pytest
pytest                                     # 全部测试；离线：pytest -m "not live"
```

除了一个测试，其他全部用模拟的 HTTP 层，不联网。唯一联网的测试只对 `https://linkdigest.dev/mcp` 调 `tools/list`（不带 Key，不花积分），并检查 `python/src/linkdigest/tool.py` 里的工具定义和线上逐字一致。

问题和建议：[GitHub Issues](https://github.com/jcaiagent7143-ui/linkdigest-mcp/issues)，或写信到 support@linkdigest.dev。

## 许可证

MIT，见 [LICENSE](LICENSE)。更新记录见 [CHANGELOG.md](CHANGELOG.md)。
