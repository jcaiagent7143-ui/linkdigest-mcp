# B站视频字幕 API：没有字幕的视频，也能拿到带时间的文字

很多 B站视频没有字幕：没有 CC 字幕，也没有 AI 字幕，读字幕轨道的接口就只能返回空。这个接口不靠字幕轨道，它**听视频里说的话**，返回每一句和它在第几秒，可以直接存成 `.srt`。

发一条 `bilibili.com/video/BV…`、`b23.tv` 短链或整段分享文案就行，不用登录 B站，不用 SESSDATA。多 P 视频用 `?p=2` 指定哪一集。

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


def clock(t):  # 83.5 秒 → 00:01:23,500
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


video = read("https://www.bilibili.com/video/BV1pGWT6DEg6")  # 换成你的链接
lines = video["transcript"]
with open("字幕.srt", "w", encoding="utf-8") as f:
    for n, line in enumerate(lines):  # 一句显示到下一句开始
        end = lines[n + 1]["t"] if n + 1 < len(lines) else line["t"] + 3
        f.write(f"{n + 1}\n{clock(line['t'])} --> {clock(end)}\n{line['text']}\n\n")
print(video["title"], "·", video["duration_seconds"], "秒 ·", len(lines), "句 ·", video["credits"], "积分")
print(*open("字幕.srt", encoding="utf-8").read().split("\n\n")[:3], sep="\n\n")
```

真实输出（这条示例已经读过，所以是 0 积分）：

```text
1.1什么是地理空间智能GeoAI · 316 秒 · 56 句 · 0 积分
1
00:00:00,000 --> 00:00:07,600
这一集只讲一件事,什么是地理空间智能,它又能帮我们解决什么问题,我们用一场暴雨来把它讲清楚。

2
00:00:07,600 --> 00:00:13,700
想象一座城市,傍晚的天气预报说今晚会有一场特大暴雨,城市中间还穿过一条河。

3
00:00:13,700 --> 00:00:20,000
市里的人最关心三件事,现在哪里已经淹了,接下来还会淹哪里,大家又应该怎么办?
```

## 拿 Key

1. 打开 [linkdigest.dev](https://linkdigest.dev/zh?ref=github-api-bilibili) 登录，注册送 5 积分，不用绑卡。
2. 控制台 → API 密钥 → 新建，放进环境变量：`export LINKDIGEST_API_KEY=ld_live_...`
3. `pip install requests`，把上面的程序存成 `bilibili.py`，运行 `python bilibili.py`。

## 返回什么

| 字段 | 内容 |
|---|---|
| `transcript[].t / .text` | 口播逐字稿，每句的起始秒数 |
| `on_screen[]` | 画面上的字，讲课的 PPT、代码也在里面（depth 选 `full` 才有） |
| `parts` | 分 P 视频：每一集的标题和秒数 |
| `title`、`author`、`posted_at`、`stats` | 标题、UP 主、发布日期、播放点赞等 |
| `key_points` | 要点，附原文引用 |
| `credits`、`cached` | 这次扣了几积分；别人读过的公开内容再读是 0 |

## 价格

| 视频 | 只要口播 `depth: "script"` | 口播 + 画面上的字 `depth: "full"` |
|---|---|---|
| 5 分钟 | 3 积分，约 ¥0.43 | 6 积分，约 ¥0.86 |
| 10 分钟 | 5 积分，约 ¥0.72 | 11 积分，约 ¥1.58 |
| 1 小时 | 30 积分，约 ¥4.32 | 选 `script` 读 |

只要口播时，买过积分的账号一条最长 2 小时。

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

- [B站视频转文字、字幕 API：参数、分 P、和其他办法的对比](https://linkdigest.dev/zh/bilibili-zhuanwenzi-api?ref=github-api-bilibili)
- [B站视频没有字幕怎么办](https://linkdigest.dev/zh/bilibili-meiyou-zimu?ref=github-api-bilibili)
- 整个合集或分 P 存成 Markdown 笔记：[`examples/bilibili`](../examples/bilibili/)
- [抖音视频文案提取 API](抖音视频文案提取-API.md) · [小红书笔记内容 API](小红书笔记内容-API-第三方.md) · [公众号文章全文 API](公众号文章全文-API.md)

*LinkDigest 是独立服务，不是B站官方产品。价格以[价格页](https://linkdigest.dev/zh/pricing?ref=github-api-bilibili)为准。*
