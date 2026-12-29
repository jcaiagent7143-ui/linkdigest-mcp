# 公众号文章全文 API：正文、图片里的字、文末链接

发一条 `mp.weixin.qq.com` 文章链接，返回 Markdown 正文、**每张图片里的文字**，还有「阅读原文」和二维码指向的地址。不用微信登录，不用自己的公众号。

很多公众号把重点放在长图和截图里，只抓网页文字会漏掉，这个接口把图上的字也读出来。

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


page = read("https://mp.weixin.qq.com/s/2fBjEf6kDX0245-tMgS5uA")  # 换成你的文章链接
print(page["title"], "·", page["author"], "·", page["posted_at"], "·", page["credits"], "积分")
print("正文", len(page["caption"]), "字：", page["caption"][:60].replace("\n", " "))
most = max(page["images"], key=lambda image: len(image["ocr"]))
print("图片", len(page["images"]), "张；字最多的一张：", most["ocr"][:80].replace("\n", " "))
with open("文章.md", "w", encoding="utf-8") as f:
    f.write(f"# {page['title']}\n\n{page['caption']}\n")
```

真实输出（这条示例已经读过，所以是 0 积分）：

```text
今年最难的机器人Demo，“机器人含量”为0 · 量子位 · 2026-09-02 · 0 积分
正文 4807 字： ##### henry 发自 凹非寺 量子位 | 公众号 QbitAI  今年5月，英伟达机器人负责人Jim Fan在一
图片 16 张；字最多的一张： TwinDEX Co-designed Data Collector and End Effector Dexterous Robot Deployment H
```

## 拿 Key

1. 打开 [linkdigest.dev](https://linkdigest.dev/zh?ref=github-api-gongzhonghao) 登录，注册送 5 积分，不用绑卡。
2. 控制台 → API 密钥 → 新建，放进环境变量：`export LINKDIGEST_API_KEY=ld_live_...`
3. `pip install requests`，把上面的程序存成 `gongzhonghao.py`，运行 `python gongzhonghao.py`。

## 返回什么

| 字段 | 内容 |
|---|---|
| `title`、`author`、`posted_at` | 标题、公众号名、发布日期 |
| `caption` | 正文，Markdown：小标题、列表、表格、链接都在 |
| `images[].ocr` | 每张图上的文字，按文章里的顺序 |
| `images[].description` | 每张图画了什么 |
| `links` | 阅读原文、正文里的网址、二维码指向的地址 |
| `key_points` | 要点，附原文引用 |
| `credits`、`cached` | 这次扣了几积分；别人读过的公开内容再读是 0 |

## 价格

| 文章 | 积分 | 价格 |
|---|---|---|
| 6 张图以内 | 1 | 约 ¥0.14 |
| 18 张图 | 3 | 约 ¥0.43 |

读的是你发来的那一篇，不提供某个公众号的历史文章列表，也不返回阅读数。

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

- [公众号文章内容获取 API：字段、状态码、批量](https://linkdigest.dev/zh/gongzhonghao-wenzhang-api?ref=github-api-gongzhonghao)
- [抖音视频文案提取 API](抖音视频文案提取-API.md) · [B站视频字幕 API](B站视频字幕-API-没有字幕的视频.md) · [小红书笔记内容 API](小红书笔记内容-API-第三方.md)

*LinkDigest 是独立服务，不是微信官方产品。价格以[价格页](https://linkdigest.dev/zh/pricing?ref=github-api-gongzhonghao)为准。*
