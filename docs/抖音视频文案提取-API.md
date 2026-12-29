# 抖音视频文案提取 API：一条链接，返回逐字稿和每句的时间

把 `v.douyin.com` 短链、完整链接，或者 App 里复制的**整段分享口令**发给一个接口，拿回视频里说的每一句话（逐字稿）和它在第几秒。不用登录抖音，不用 Cookie，不用自己下载视频、接语音识别。

LinkDigest 是做这件事的：AI 和程序打不开视频，它把视频读成文字交给它们。

## 程序和它的输出

```python
import os, sys, requests

API = "https://linkdigest.dev/api/v1/digest"
H = {"Authorization": f"Bearer {os.environ['LINKDIGEST_API_KEY']}"}  # 控制台 → API 密钥


def read(link, depth="full"):
    r = requests.post(API, headers=H, json={"url": link, "depth": depth}, timeout=120)
    while r.status_code == 202:  # 还在读，每次最多等 20 秒
        r = requests.get(r.json()["poll_url"], headers=H, params={"wait": 20}, timeout=120)
    if not r.ok:  # 没读到不扣积分，这句话说明原因
        sys.exit(r.json()["error"])
    return r.json()


video = read("https://v.douyin.com/VeXgdE_QwTE")  # 换成你的链接，或整段分享口令
print(video["title"], "·", video["author"], "·", video["duration_seconds"], "秒 ·", video["credits"], "积分")
for line in video["transcript"][:4]:
    t = int(line["t"])
    print(f"[{t // 60:02}:{t % 60:02}] {line['text']}")
print("画面上的字：", len(video["on_screen"]), "段")
for part in video["chapters"][:3]:  # 分段目录
    print("第", int(part["t"]), "秒起：", part["title"])
```

真实输出（这条示例已经读过，所以是 0 积分）：

```text
硅谷的AI一人公司这么牛了? · 第二次用火Fire2.0 · 142.5 秒 · 0 积分
[00:00] 一个九百人的公司的二号位 CTO 离职了，出来一个人干了一个更牛的。
[00:04] 就你可以说这个可能是一个几百人的团队做出来的，我觉得是合理的，但他是一个人做出来。
[00:10] 在国内知道他的人还并不多。
[00:12] 有一个创业公司，硅谷的，叫 Webflow，你听过吗？
画面上的字： 18 段
第 0 秒起： 引言
第 16 秒起： Webflow
第 42 秒起： Ploy
```

## 拿 Key

1. 打开 [linkdigest.dev](https://linkdigest.dev/zh?ref=github-api-douyin) 登录，注册送 5 积分，不用绑卡。
2. 控制台 → API 密钥 → 新建，放进环境变量：`export LINKDIGEST_API_KEY=ld_live_...`
3. `pip install requests`，把上面的程序存成 `douyin.py`，运行 `python douyin.py`。

## 返回什么

| 字段 | 内容 |
|---|---|
| `title`、`author`、`posted_at` | 标题、作者、发布日期 |
| `transcript[].t / .text` | 口播逐字稿，每句的起始秒数 |
| `on_screen[].t / .text` | 画面上的字和出现的时间（depth 选 `full` 才有） |
| `images[].ocr` | 图文作品：每张图里的字 |
| `stats` | 点赞、评论、收藏、分享，附统计日期 |
| `chapters` | 分段目录：每段的标题和起始秒数 |
| `key_points` | 要点，附原文引用 |
| `credits`、`cached` | 这次扣了几积分；别人读过的公开内容再读是 0 |

## 价格

| 视频 | 只要口播 `depth: "script"` | 口播 + 画面上的字 `depth: "full"` |
|---|---|---|
| 1 分钟 | 1 积分，约 ¥0.14 | 2 积分，约 ¥0.29 |
| 5 分钟 | 3 积分，约 ¥0.43 | 6 积分，约 ¥0.86 |
| 30 分钟 | 15 积分，约 ¥2.16 | 31 积分，约 ¥4.46（要月付方案） |

按 ¥36 = 250 积分算，一次付清，不过期，支付宝或微信都能付。没读到不扣积分。

## 一次读很多条

`POST /api/v1/digest/batch`，把链接放进 `urls`：免费账号一批 10 条，买过积分 100 条。能直接跑的批量程序：[`examples/python/douyin_batch.py`](../examples/python/douyin_batch.py)，存成表格的：[`examples/python/links_to_csv.py`](../examples/python/links_to_csv.py)。

## 让 AI 直接调用

不写程序也行。Claude Code：

```bash
claude mcp add --scope user --transport http linkdigest https://linkdigest.dev/mcp/oauth
```

Codex：

```bash
codex mcp add linkdigest --url https://linkdigest.dev/mcp/oauth
```

登录一次，以后把链接发给它就行。其他客户端见[仓库首页](../README.zh-CN.md#mcp-配置)。

## 相关

- [抖音视频转文字 API：参数、状态码、准确率怎么测的](https://linkdigest.dev/zh/douyin-wenan-api?ref=github-api-douyin)
- [Python 批量把抖音链接转成文字稿、字幕和表格](https://linkdigest.dev/zh/python-douyin-zhuanwenzi?ref=github-api-douyin)
- [B站视频字幕 API](B站视频字幕-API-没有字幕的视频.md) · [小红书笔记内容 API](小红书笔记内容-API-第三方.md) · [公众号文章全文 API](公众号文章全文-API.md)

*LinkDigest 是独立服务，不是抖音官方产品。价格以[价格页](https://linkdigest.dev/zh/pricing?ref=github-api-douyin)为准。*
