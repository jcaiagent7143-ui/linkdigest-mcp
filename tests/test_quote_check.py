"""skills/quote-check: a quote passes only when the source really holds it.

Run: python3 -m unittest discover -s tests
"""
import contextlib
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import unittest

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skills" / "quote-check"
spec = importlib.util.spec_from_file_location("check_quotes", SKILL / "scripts" / "check_quotes.py")
check_quotes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_quotes)


def run(source, summary, *options, name="source.md"):
    """The checker's exit code, what it printed and what it said on standard error."""
    with tempfile.TemporaryDirectory() as folder:
        files = []
        for file, text in ((name, source), ("summary.md", summary)):
            path = pathlib.Path(folder) / file
            path.write_text(text, encoding="utf-8")
            files.append(str(path))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_quotes.main(files + list(options))
        return code, out.getvalue(), err.getvalue()


def found(source, quote):
    return check_quotes.Source([("source", source)]).find(quote) is not None


class Quotes(unittest.TestCase):
    def test_what_does_not_count(self):
        source = "[00:12] 新规从明年一月一日起执行，过渡期是三个月。\n[00:20] 先登记，后发放。"
        for quote in ("新规从明年一月一日起执行，过渡期是三个月", "新规从明年一月一日起执行 过渡期是三个月。",
                      "新规从明年一月一日起执行\n过渡期是三个月", "过渡期是三个月。先登记，后发放"):
            self.assertTrue(found(source, quote), quote)
        self.assertTrue(found("ＡＢＣ 公司的 Revenue rose.", "ABC 公司的 revenue rose"))

    def test_every_character_counts(self):
        source = "新规从明年一月一日起执行，过渡期是三个月。"
        for quote in ("过渡期是六个月", "过渡期为三个月", "新规从今年一月一日起执行", "过渡期是三个月整"):
            self.assertFalse(found(source, quote), quote)

    def test_a_number_is_compared_whole(self):
        for source, good, bad in (
            ("利率是 3.5%，比去年低。", ("利率是3.5%", "利率是 3.5 %"), ("利率是 35%", "利率是 3%", "利率是 3.5，", "5%，比去年低")),
            ("一共 1,200 人报名。", ("一共 1200 人报名", "一共1,200人"), ("一共 120 人报名", "200 人报名")),
            ("利润增长 -5%。", ("利润增长 -5%", "利润增长−5%"), ("利润增长 5%", "5%")),
            ("大约 1-3 天到货。", ("大约 1-3 天到货", "大约1～3天"), ("大约 13 天到货",)),
            ("征收率是百分之三十。", ("征收率是百分之三十",), ("征收率是百分之三", "十。")),
            ("年化三点五个点。", ("年化三点五个点",), ("年化三", "五个点")),
            ("预算有 5 万元。", ("预算有 5 万元",), ("预算有 5",)),
            ("The fee is $30 a month.", ("the fee is $30 a month",), ("the fee is 30 a month", "30 a month", "the fee is $3")),
        ):
            for quote in good:
                self.assertTrue(found(source, quote), (source, quote))
            for quote in bad:
                self.assertFalse(found(source, quote), (source, quote))

    def test_a_word_is_not_cut_in_half(self):
        source = "He was unable to finish it. 我们用的是 GPT4 模型。"
        self.assertTrue(found(source, "unable to finish it"))
        self.assertFalse(found(source, "able to finish it"))
        self.assertFalse(found(source, "unable to fin"))
        self.assertFalse(found(source, "我们用的是 GPT"))

    def test_words_next_to_numerals_still_pass(self):
        for source, quote in (("重点三个方面都要看。", "三个方面都要看"), ("唯一一个问题是时间。", "一个问题是时间"),
                              ("他有5万人。", "5万人"), ("2025年12月25日开会", "12月25日开会")):
            self.assertTrue(found(source, quote), quote)

    def test_a_shortened_quote(self):
        source = "销售额应当按纳税义务发生时间，计入对应税款所属期的销售额。" + "中间还有别的话。" * 100 + "最后讲发票。"
        self.assertTrue(found(source, "销售额应当按纳税义务发生时间……所属期的销售额"))
        self.assertTrue(found(source, "销售额应当...对应税款所属期"))
        self.assertFalse(found(source, "计入对应税款……销售额应当按"), "the parts stand in another order")
        self.assertFalse(found(source, "销售额应当……最后讲发票"), "the parts stand far apart")

    def test_a_quote_written_with_its_time(self):
        source = "[02:50] 按发生时间计入。\n[03:10] 下一条。"
        self.assertTrue(found(source, "[02:50] 按发生时间计入"))
        self.assertTrue(found(source, "（2:50）按发生时间计入"))
        self.assertFalse(found(source, "[03:10] 按发生时间计入"))


class Places(unittest.TestCase):
    BATCH = (
        "# 一位博主\n\n## 1. 第一条视频\n\n**Source:** https://example.com/1  \n**Platform:** douyin  \n"
        "**Posted:** 2026-01-01  \n\n### Transcript (asr)\n\n[0:04~] 先把编码查清楚。\n\n"
        "### Images\n\nimage 1: 一张写着编码的表格\n编码要查三遍\n\n"
        "### Key points (model)\n\n- 博主建议马上更换系统\n\n"
        "## 2. 第二条视频\n\n**Platform:** douyin  \n**Posted:** 2026-02-01  \n\n### Transcript (asr)\n\n[1:02:03] 再看合同。\n"
    )

    def test_title_day_and_time(self):
        source = check_quotes.Source([("batch.md", self.BATCH)])
        first, second = source.place(source.find("先把编码查清楚")), source.place(source.find("再看合同"))
        self.assertEqual((first["heading"], first["day"], first["time"]), ("1. 第一条视频", "2026-01-01", "00:04"))
        self.assertEqual((second["heading"], second["day"], second["time"]), ("2. 第二条视频", "2026-02-01", "1:02:03"))

    def test_words_of_a_model_cannot_back_a_quote(self):
        self.assertTrue(found(self.BATCH, "编码要查三遍"))
        self.assertFalse(found(self.BATCH, "博主建议马上更换系统"))
        self.assertFalse(found(self.BATCH, "一张写着编码的表格"))
        digest = ("# 标题\n\n**Platform:** bilibili\n\n## Key points\n\n- 要点由模型写\n\n## Outline / 大纲\n\n大纲也由模型写\n\n"
                  "## Transcript\n\n`≈00:02` 这句是原话\n\n## 爆款拆解\n\n### 钩子\n\n拆解也由模型写\n")
        self.assertTrue(found(digest, "这句是原话"))
        for quote in ("要点由模型写", "大纲也由模型写", "拆解也由模型写"):
            self.assertFalse(found(digest, quote), quote)

    def test_other_files_count_whole(self):
        self.assertTrue(found("# 会议记录\n\n## Key points\n\n- 下周三交付\n", "下周三交付"))

    def test_subtitle_files(self):
        srt = ("1\n00:00:01,000 --> 00:00:03,000\n<i>The rate is 30% this year,</i>\n\n"
               "2\n00:00:03,000 --> 00:00:05,000\nnot 20% as many people think.\n")
        source = check_quotes.Source([("a.srt", srt)])
        self.assertEqual(source.place(source.find("the rate is 30% this year, not 20% as many"))["time"], "00:01")
        rolling = ("WEBVTT\n\n00:01.000 --> 00:02.000\nwe start here\n\n00:02.000 --> 00:03.000\nwe start here\nand go on\n\n"
                   "00:03.000 --> 00:04.000\nand go on\nto the end\n")
        self.assertTrue(found(rolling, "we start here and go on to the end"))


class Answers(unittest.TestCase):
    def test_the_example(self):
        source, summary = ((SKILL / "examples" / name).read_text(encoding="utf-8") for name in ("source.md", "summary.md"))
        code, out, _ = run(source, summary, "--all")
        self.assertEqual(code, 1)
        self.assertIn("对上：新的投放时间从明年一月一日开始", out)
        self.assertIn("没对上：试行六个月", out)
        self.assertIn("2026-12-20，00:21）：第二，试行三个月", out)
        self.assertIn("  原文里没有相近的句子", out)
        self.assertTrue(out.endswith("4 句原话，2 句逐字对上\n"))

    def test_exit_codes(self):
        self.assertEqual(run("今天下雨，明天晴。", "天气：「今天下雨，明天晴」")[:2], (0, "1 句原话，1 句逐字对上\n"))
        code, out, err = run("今天下雨，明天晴。", "没有原话的总结")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("「」", err)
        with self.assertRaises(SystemExit) as stop, contextlib.redirect_stderr(io.StringIO()):
            check_quotes.main(["only-one-file.md"])
        self.assertEqual(stop.exception.code, 2)

    def test_other_marks_and_english(self):
        code, out, _ = run("It rained all day.", "Weather: “it rained all day”.")
        self.assertEqual((code, out), (0, "1 quotes, 1 found word for word\n"))
        self.assertEqual(run("It rained all day.", 'Weather: "it rained all night".')[0], 1)
        self.assertEqual(run("今天下雨。", "《今天下雨》", "--marks", "《》")[0], 0)

    def test_short_words_in_marks_are_not_quotes(self):
        self.assertEqual(run("今天下雨，明天晴。", "「天气」：「今天下雨，明天晴」")[1], "1 句原话，1 句逐字对上\n")

    def test_json(self):
        code, out, _ = run("[00:05] 今天下雨，明天晴。", "「今天下雨，明天晴」「今天下雪，明天晴」", "--json")
        answer = json.loads(out)
        self.assertEqual((code, answer["quotes"], answer["found"]), (1, 2, 1))
        self.assertEqual(answer["items"][0]["time"], "00:05")
        self.assertEqual(answer["items"][1]["closest"]["text"], "今天下雨，明天晴。")


if __name__ == "__main__":
    sys.exit(unittest.main())
