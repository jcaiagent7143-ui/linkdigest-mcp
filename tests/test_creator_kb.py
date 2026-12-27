"""skills/creator-knowledge-base/scripts/creator_kb.py against a small service of its own: no network, no key, no credits."""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "skills/creator-knowledge-base/scripts/creator_kb.py"
HOME = "https://www.douyin.com/user/MS4wLjABAAAAexample"


def box(first, titles, evil=False):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("00 目录.md", "# 目录")
        for n, title in enumerate(titles, 1):
            z.writestr(f"{n:02d} {title}.md", f"# {title}\n\n原视频：<https://www.douyin.com/video/{first + n}>\n\n[0:00] 第一句")
        if evil:
            z.writestr("../../09 逃出去.md", "# 逃出去\n\n原视频：<https://www.douyin.com/video/999>")
    return out.getvalue()


class Service:
    """Answers in the order they are listed; keeps what was asked."""

    def __init__(self, answers):
        self.asked = asked = []
        answers = list(answers)

        class Handler(BaseHTTPRequestHandler):
            def reply(self):
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                asked.append((self.command, self.path, json.loads(body) if body else None, self.headers.get("Authorization")))
                status, answer, *more = answers.pop(0)
                raw = answer if isinstance(answer, bytes) else json.dumps(answer).encode()
                self.send_response(status)
                for name, value in (more[0] if more else {}).items():
                    self.send_header(name, value)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            do_GET = do_POST = reply

            def log_message(self, *_):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.address = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def batch(taken, cursor, **more):
    return 200, {"creator": {"name": "一位博主", "posts": 60}, "taken": taken, "credits_estimate": taken * 2, "batch_id": "b" if taken else None, "cursor": cursor, **more}


class CreatorKnowledgeBase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.out = pathlib.Path(self.folder.name) / "知识库"

    def tearDown(self):
        self.folder.cleanup()

    def run_it(self, answers, *arguments, key="ld_live_test"):
        spec = importlib.util.spec_from_file_location("creator_kb", SCRIPT)
        kb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(kb)
        service = Service(answers)
        out, err = io.StringIO(), io.StringIO()
        env = {"LINKDIGEST_API_KEY": key, "NO_PROXY": "*", "no_proxy": "*"}
        try:
            with mock.patch.dict(os.environ, env), mock.patch.object(kb, "BATCH", service.address + "/batch"), mock.patch.object(kb.time, "sleep"), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = kb.main([*arguments, "--out", str(self.out)])
        finally:
            service.close()
        self.asked, self.err = service.asked, err.getvalue()
        return code

    def files(self):
        return sorted(str(p.relative_to(self.out)) for p in self.out.rglob("*.md"))

    def test_batch_after_batch_into_one_folder(self):
        code = self.run_it([(503, {"error": "listing"}, {"Retry-After": "1"}), batch(2, "c1"), (202, {}), (200, box(0, ["甲", "乙"])), batch(1, None), (200, box(2, ["丙"]))],
                           HOME, "--count", "60", "--one-file")
        self.assertEqual(code, 0, self.err)
        self.assertEqual([p for p in self.files() if "合并" not in p], ["001 甲.md", "002 乙.md", "003 丙.md", "目录/第 1 条起.md", "目录/第 3 条起.md"])
        merged = [p.read_text(encoding="utf-8") for p in sorted((self.out / "合并").glob("*.md"))]
        self.assertEqual([t.count("原视频") for t in merged], [2, 1])
        self.assertFalse(any("# 目录" in t for t in merged))
        posts = [body for method, _, body, _ in self.asked if method == "POST"]
        self.assertEqual([(p["count"], p["cursor"]) for p in posts], [(50, None), (50, None), (50, "c1")])
        self.assertTrue(all(auth == "Bearer ld_live_test" for *_, auth in self.asked))

    def test_it_goes_on_where_it_stopped_and_ends(self):
        self.run_it([batch(1, "c1"), (200, box(0, ["甲"]))], HOME, "--count", "1")
        self.run_it([batch(1, None), (200, box(1, ["乙"]))], HOME, "--count", "1")
        self.assertEqual(self.asked[0][2]["cursor"], "c1")
        self.assertEqual(self.run_it([], HOME, "--count", "1"), 0)
        self.assertEqual(self.asked, [])  # nothing left of theirs: nothing is asked, nothing charged
        self.run_it([batch(1, "c1"), (200, box(0, ["甲"]))], HOME, "--count", "1", "--again")
        self.assertIsNone(self.asked[0][2]["cursor"])
        self.assertEqual([p for p in self.files() if "目录" not in p], ["001 甲.md", "002 乙.md"])  # read again: the same file

    def test_the_newest_start_at_the_top_each_time(self):
        for _ in range(2):
            self.run_it([batch(1, "c1"), (200, box(0, ["甲"]))], HOME, "--sort", "new", "--count", "1")
            self.assertEqual((self.asked[0][2]["sort"], self.asked[0][2]["cursor"]), ("new", None))

    def test_a_name_cannot_leave_the_folder(self):
        self.run_it([batch(2, None), (200, box(0, ["甲"], evil=True))], HOME)
        self.assertTrue(all(p.is_relative_to(self.out) for p in pathlib.Path(self.folder.name).rglob("*.md")))

    def test_the_price_reads_nothing(self):
        code = self.run_it([(200, {"creator": {"name": "一位博主", "posts": 60}, "taken": 20, "credits_estimate": 40, "credits_listing": 1, "all_posts_estimate": {"credits": 118}})], HOME, "--price")
        self.assertEqual(code, 0)
        self.assertEqual({k: self.asked[0][2][k] for k in ("dry_run", "pay")}, {"dry_run": True, "pay": True})
        self.assertIn("全部约 118 积分", self.err)
        self.assertFalse(self.out.exists())

    def test_refusals_say_what_to_do(self):
        for status, code in ((401, 3), (402, 4), (422, 5)):
            self.assertEqual(self.run_it([(status, {"error": "no", "next_zh": "打开这个链接付款"})], HOME), code)
            self.assertIn("打开这个链接付款", self.err)
        self.assertEqual(self.run_it([], HOME, key=""), 2)
        self.assertIn("linkdigest.dev/signin", self.err)


if __name__ == "__main__":
    unittest.main()
