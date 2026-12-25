---
name: quote-check
description: "总结附原话，逐字核对 / check that every quote in a summary really stands in the source. 用户要总结逐字稿、字幕、会议记录、文章或长文档，并且说「别瞎编」「每条带原文」「总结要有依据」「引用要准确」时使用；手里已经有一份总结，要「核对一下有没有编」时也用它。做法：每个要点后面附一句「」里的原话，再由脚本去原文里逐字查找，对上的给出标题、日期和时间，没对上的列出最接近的原文，改完再查。只用 Python 标准库，在本机运行，不联网，不要 Key。"
version: 1.0.0
homepage: https://linkdigest.dev/zh?ref=skill-quote-check
metadata: {"openclaw":{"requires":{"anyBins":["python3"]},"homepage":"https://linkdigest.dev/zh?ref=skill-quote-check"}}
---

# 总结附原话，逐字核对

AI 写的总结读着都通顺，看不出哪句是原文说过的。用这个技能，每个要点都带一句原话，再由脚本去原文里逐字查找。找得到，才算有依据。

*English: every point in a summary carries a quote, and a script looks each quote up in the source, character by character. Steps in English are at the end.*

## 怎么做

1. **把原文存成文件**，`.md`、`.txt`、`.srt`、`.vtt` 都行：逐字稿、字幕、会议记录、文章。要完整的原文，不能是摘要。有好几份就存成好几个文件。手里只有视频链接，看下面「只有视频链接」。
2. **写总结，每个要点后面附一句原话**，存成 `summary.md`：
   - 原话放在「」里，照抄，一字不改，15–40 个字。太长可以用「……」省略中间。
   - 原文带标题、日期、时间的，写在原话后面，方便回头找。
   - 「」只用来放原话；产品名、强调的词不要用它。
   - 找不到原话支持的要点，不写。
3. **运行脚本**，原文在前，总结放最后：

   ```bash
   python3 {baseDir}/scripts/check_quotes.py 原文.md summary.md --all
   ```

4. **没对上的，一条一条处理**。脚本会给出最接近的原文：
   - 抄错了字，改成原文的写法；
   - 数字不一样，要点里的数字也一起改；
   - 原文里没有，删掉这个要点。

   改完再跑一遍，直到全部对上。不要靠去掉「」、换记号或调大 `--min` 让它通过。
5. **交给用户**：总结，再加上脚本的最后一行，比如「41 句原话，41 句逐字对上」。还有没解决的，直接说是哪几句。

## 先看一眼效果

```bash
python3 {baseDir}/scripts/check_quotes.py {baseDir}/examples/source.md {baseDir}/examples/summary.md --all
```

```
对上：新的投放时间从明年一月一日开始，早上七点到九点，晚上六点到八点（示例：垃圾分类说明会（虚构的逐字稿），2026-12-20，00:08）
没对上：试行六个月，试行期内不罚款，只提醒
  最接近的原文（示例：垃圾分类说明会（虚构的逐字稿），2026-12-20，00:21）：第二，试行三个月，试行期内不罚款，只提醒。
对上：厨余占全部垃圾的 52.5%，分出来就能减掉一半的量（示例：垃圾分类说明会（虚构的逐字稿），2026-12-20，00:30）
没对上：屡次不改的住户会在公告栏里通报
  原文里没有相近的句子
4 句原话，2 句逐字对上
```

## 怎样算对上

- 标点、空格、换行、全角半角、大小写、行首的时间标记不算差别；汉字、字母、数字一个都不能差。
- 数字按整个数比：3.5% 不是 35%，30 不是 30%，-5 不是 5，「百分之三」不能从「百分之三十」里截出来。
- 省略过的原话，每一段都要在原文里，顺序一样，而且离得不远。
- 原话前面写了时间（`[02:50] ……`），时间也要对。
- 原文是 LinkDigest 导出的 Markdown 时，只认标题、正文、逐字稿、画面和图片里的字、评论；要点、大纲这些由模型写的部分不算原文。

| 参数 | 作用 |
| --- | --- |
| `--all` | 对上的也列出来，带标题、日期、时间 |
| `--json` | 输出 JSON，方便接到别的程序里 |
| `--marks “”` | 换成别的记号；不写时先认「」，没有再认 “” 和 "" |
| `--min 4` | 少于几个字的不当作原话，默认 4 |
| `--lang en` | 用英文回答，默认跟总结的语言 |

退出码：0 全部对上，1 有没对上的，2 总结里没有可核对的原话。可以放进 CI 或定时任务里当检查用。

对上，说明原文里确实有这句话；要点有没有理解对、这句话本身对不对，还要看上下文。

## 只有视频链接

先把视频读成带时间的逐字稿。抖音、小红书、B站 6 分钟以内的视频，在 [linkdigest.dev/zh](https://linkdigest.dev/zh?ref=skill-quote-check) 贴链接就给全文，不用注册。要在 agent 里直接读，用本仓库的 `linkdigest-video-transcript`；一次读一个博主的很多条，用 `douyin-batch-to-text`。脚本认得它们的标题、日期和时间标记。

## In English

1. Save the complete source as a file (`.md`, `.txt`, `.srt`, `.vtt`), not a summary of it.
2. Write the summary with one quote per point, between 「 and 」 (or “ and ”), copied without a single change, about 10 to 30 words. Use the marks for quotes only. Leave out any point you cannot back with a quote.
3. Run `python3 {baseDir}/scripts/check_quotes.py SOURCE summary.md --all`, sources first, summary last.
4. For each quote that is not found, compare it with the closest passage shown: correct the wording, correct the number in the point as well, or delete the point. Run it again until every quote is found. Never drop the marks or raise `--min` to make it pass.
5. Hand over the summary with the script's last line.

Exit codes: 0 every quote found, 1 at least one not found, 2 nothing to check.

## Privacy

The script reads the files you name and prints its answer. It opens no network connection and keeps nothing. Source: https://github.com/jcaiagent7143-ui/linkdigest-mcp/tree/main/skills/quote-check · support@linkdigest.dev
