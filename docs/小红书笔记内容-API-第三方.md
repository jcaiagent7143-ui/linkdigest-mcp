# 小红书笔记内容 API（第三方）：正文、每张图里的字、视频口播

小红书没有对外开放读笔记内容的 API。官方开放平台给电商商家和广告主用，读不了别人的公开笔记。这是一个第三方接口：发一条笔记链接、`xhslink` 短链或整段分享文案，返回正文、**每张图片里的文字**、话题标签、点赞收藏；视频笔记还有口播逐字稿。

不用登录小红书，不用 Cookie。链接请原样发，不要删掉 `xsec_token`，很多笔记没有它就打不开。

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


note = read("https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share")  # 换成你的链接，或整段分享文案
print(note["title"], "·", note["author"], "·", note["posted_at"], "·", note["credits"], "积分")
print("图片", len(note["images"]), "张，图里共", sum(len(i["ocr"]) for i in note["images"]), "字")  # 正文在 note["caption"]
for n, image in enumerate(note["images"][:3], 1):  # 每张图里的字，原样抄出
    print("图", n, "：", image["ocr"][:60].replace("\n", " "))
```

真实输出（这条示例已经读过，所以是 0 积分）：

```text
自进化（Self-evolving／RSI），一篇就够了 · 周星星 · 2026-07-31 · 0 积分
图片 16 张，图里共 5129 字
图 1 ： 分类 LLM · 自进化 日期 2026 年 7 月 30 日 篇幅 1.4 万字 阅读 约 25 分钟 自进化 (Se
图 2 ： Improve itself Harness Learn without Gold Answers Models Opt
图 3 ： Autoresearch Progress: 83 Experiments, 15 Kept Improvements
```

## 拿 Key

1. 打开 [linkdigest.dev](https://linkdigest.dev/zh?ref=github-api-xiaohongshu) 登录，注册送 5 积分，不用绑卡。
2. 控制台 → API 密钥 → 新建，放进环境变量：`export LINKDIGEST_API_KEY=ld_live_...`
3. `pip install requests`，把上面的程序存成 `xiaohongshu.py`，运行 `python xiaohongshu.py`。

## 返回什么

| 字段 | 内容 |
|---|---|
| `title`、`author`、`posted_at` | 标题、作者、发布日期 |
| `caption` | 正文，原样，含换行和表情 |
| `images[].ocr` | 每张图里的文字，按笔记里的顺序 |
| `images[].description` | 每张图画了什么，一句话 |
| `transcript[]` | 视频笔记的口播逐字稿，每句的起始秒数 |
| `tags`、`stats` | 话题标签；点赞、收藏、评论、分享 |
| `credits`、`cached` | 这次扣了几积分；别人读过的公开内容再读是 0 |

## 价格

| 笔记 | 积分 | 价格 |
|---|---|---|
| 图文，6 张图以内 | 1 | 约 ¥0.14 |
| 图文，18 张图 | 3 | 约 ¥0.43 |
| 视频，1 分钟，口播 + 画面上的字 | 2 | 约 ¥0.29 |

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

- [小红书笔记内容 API：Python 批量获取，存成表格](https://linkdigest.dev/zh/xiaohongshu-biji-api?ref=github-api-xiaohongshu)
- [小红书有官方 API 吗？能读笔记内容吗？](https://linkdigest.dev/zh/xiaohongshu-guanfang-api?ref=github-api-xiaohongshu)
- [抖音视频文案提取 API](抖音视频文案提取-API.md) · [B站视频字幕 API](B站视频字幕-API-没有字幕的视频.md) · [公众号文章全文 API](公众号文章全文-API.md)

*LinkDigest 是独立服务，不是小红书官方产品。价格以[价格页](https://linkdigest.dev/zh/pricing?ref=github-api-xiaohongshu)为准。*
