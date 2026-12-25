"""Every published skill script runs, with a key and without one.

Suggested in issue #2: run each script both ways before it goes out.

Nothing here leaves this computer: a small server on 127.0.0.1 stands in for
linkdigest.dev and hands out prepared answers, and no key is needed.

Run: python3 -m unittest discover -s tests
"""
import builtins
import contextlib
import functools
import hashlib
import http.server
import importlib.util
import io
import json
import os
import pathlib
import re
import subprocess
import symtable
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

SKILLS = pathlib.Path(__file__).resolve().parents[1] / "skills"
SCRIPTS = sorted(SKILLS.glob("*/scripts/*.py"))
LINK = "https://example.com/video/1"


def distinct(paths):
    """One path for each different file: most skills carry the same client."""
    seen = {}
    for path in paths:
        seen.setdefault(hashlib.sha256(path.read_bytes()).hexdigest(), path)
    return list(seen.values())


CLIENTS = distinct(p for p in SCRIPTS if p.name == "linkdigest.py")
OTHERS = distinct(p for p in SCRIPTS if p.name != "linkdigest.py")


def undefined(source, name="script.py"):
    """The names a script uses and never defines: a NameError waiting for its branch to run."""
    top = symtable.symtable(source, name, "exec")
    known = set(dir(builtins)) | {"__file__", "__name__", "__doc__"}
    known |= {s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    missing = set()

    def walk(table):
        for symbol in table.get_symbols():
            if symbol.is_referenced() and symbol.is_global() and symbol.get_name() not in known:
                missing.add(symbol.get_name())
        for child in table.get_children():
            walk(child)

    walk(top)
    return missing


def command(path, *arguments):
    """The script as somebody starts it who has set nothing up: no key, no home folder, no network."""
    with tempfile.TemporaryDirectory() as home:
        env = {"PATH": os.environ.get("PATH", ""), "HOME": home, "USERPROFILE": home, "PYTHONIOENCODING": "utf-8"}
        env.update(dict.fromkeys(("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"), "http://127.0.0.1:9"))
        if "SYSTEMROOT" in os.environ:
            env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
        done = subprocess.run([sys.executable, str(path), *arguments], stdin=subprocess.DEVNULL, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")


class Site:
    """linkdigest.dev for one test: prepared answers by address, and the requests that arrived."""

    def __init__(self, answers):
        self.answers = {where: list(what) if isinstance(what, list) else [what] for where, what in answers.items()}
        self.seen = []
        site = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def reply(self):
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                path = self.path.split("?")[0]
                site.seen.append((self.command, path, dict(self.headers), json.loads(body) if body else None))
                queue = site.answers.get(self.command + " " + path) or [(404, {"error": "not prepared: " + path})]
                status, payload = queue.pop(0) if len(queue) > 1 else queue[0]
                data = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = do_POST = reply

            def log_message(self, *_):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.address = "http://127.0.0.1:%d" % self.server.server_address[1]

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.server.server_close()

    def requests(self, where):
        return [r for r in self.seen if r[0] + " " + r[1] == where]


class Clock:
    """Waiting takes no time here: sleep() only moves the clock on."""

    def __init__(self):
        self.ahead = 0.0

    def sleep(self, seconds):
        self.ahead += seconds

    def monotonic(self):
        return time.monotonic() + self.ahead

    def time(self):
        return time.time() + self.ahead


class Run:
    """One run of the client against a prepared site."""

    def __init__(self, path, answers, *arguments, key="", saved=None, stdin=""):
        spec = importlib.util.spec_from_file_location("client_under_test", path)
        client = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(client)
        env = {k: v for k, v in os.environ.items() if k != "LINKDIGEST_API_KEY"}
        env.update({"NO_PROXY": "*", "no_proxy": "*"})
        if key:
            env["LINKDIGEST_API_KEY"] = key
        out, err = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as home, Site(answers) as site:
            folder = os.path.join(home, ".linkdigest-device")
            files = {"DEVICE_DIR": folder, "START_FILE": os.path.join(folder, "start.json"), "KEY_FILE": os.path.join(folder, "key.json")}
            if saved:
                os.makedirs(folder)
                with open(files["KEY_FILE"], "w", encoding="utf-8") as file:
                    json.dump({"api_key": saved}, file)
            with mock.patch.multiple(client, API=site.address + "/digest", DEVICE_API=site.address + "/device", time=Clock(), **files), \
                    mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sys, "stdin", io.StringIO(stdin)), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    self.code = client.main(list(arguments))
                except SystemExit as stopped:
                    self.code = stopped.code
            self.kept = {}
            for name in ("START_FILE", "KEY_FILE"):
                if os.path.exists(files[name]):
                    with open(files[name], encoding="utf-8") as file:
                        self.kept[name] = (json.load(file), os.stat(files[name]).st_mode & 0o777)
        self.out, self.err, self.site = out.getvalue(), err.getvalue(), site

    def sent(self):
        """The one read asked for: its headers and its body."""
        (_, _, headers, body), = self.site.requests("POST /digest")
        return headers, body


CODE = (200, {"device_code": "d-1", "interval": 5, "message_zh": "打开链接，输入 123456", "message_en": "Open the link and enter 123456"})
LOOK = (200, {"done": True, "title": "一条视频", "author": "作者", "platform": "douyin", "posted_at": "2026-12-01", "credits": 0, "cached": False,
              "key_points": ["第一点", "第二点"], "stats": {"likes": 1, "collects": 2, "comments": 3, "shares": 4},
              "images_read": 0, "images_total": 0, "ocr_count": 5, "transcript_count": 6})
READ = (200, {"platform": "douyin", "title": "一条视频", "credits": 4, "cached": False, "raw_markdown": "# 一条视频\n\n[00:01] 第一句"})
JOB = (202, {"jobId": "j-1", "status": "queued"})
BUSY = (202, {"jobId": "j-1", "status": "running", "stage": "transcribing"})


class EveryScript(unittest.TestCase):
    def test_there_are_scripts(self):
        self.assertGreater(len(SCRIPTS), 60)
        self.assertTrue(CLIENTS and OTHERS)

    def test_uses_no_name_it_does_not_define(self):
        for path in SCRIPTS:
            with self.subTest(path.relative_to(SKILLS)):
                self.assertEqual(undefined(path.read_text(encoding="utf-8"), str(path)), set())

    def test_a_missing_function_is_noticed(self):
        for path in CLIENTS:
            source = path.read_text(encoding="utf-8")
            for name in ("emit", "fail"):
                with self.subTest(path.relative_to(SKILLS), without=name):
                    self.assertIn("def %s(" % name, source)
                    self.assertEqual(undefined(source.replace("def %s(" % name, "def other_%s(" % name)), {name})

    def test_the_scripts_a_skill_names_are_there(self):
        for page in sorted(SKILLS.glob("*/SKILL.md")):
            for name in set(re.findall(r"scripts/([a-z0-9_]+\.py)", page.read_text(encoding="utf-8"))):
                with self.subTest(page.parent.name, script=name):
                    self.assertTrue((page.parent / "scripts" / name).is_file())

    def test_help_and_an_empty_call(self):
        for path in distinct(SCRIPTS):
            with self.subTest(path.relative_to(SKILLS)):
                code, out, _ = command(path, "--help")
                self.assertEqual(code, 0)
                self.assertIn("usage:", out)
                code, _, err = command(path)
                self.assertNotEqual(code, 0)
                self.assertTrue(err.strip())
                self.assertNotIn("Traceback", err)


def each_client(test):
    """Runs a test for every different client and reports each one apart."""
    @functools.wraps(test)
    def run(self):
        for path in CLIENTS:
            with self.subTest(path.parents[1].name):
                test(self, path)
    return run


class WithoutAKey(unittest.TestCase):
    @each_client
    def test_a_free_look(self, path):
        run = Run(path, {"POST /device/code": CODE, "POST /digest": LOOK}, LINK, "--depth", "script", "--breakdown")
        self.assertEqual(run.code, 0, run.err)
        for text in ("输入 123456", "一条视频", "- 第一点", "- 第二点"):
            self.assertIn(text, run.out)
        headers, body = run.sent()
        self.assertNotIn("Authorization", headers)
        self.assertEqual(body, {"url": LINK, "depth": "script"})
        self.assertIn(path.parents[1].name, headers["User-Agent"])

    @each_client
    def test_a_look_that_takes_a_while(self, path):
        run = Run(path, {"POST /device/code": CODE, "POST /digest": JOB, "GET /digest/j-1": [BUSY, BUSY, LOOK]}, LINK)
        self.assertEqual(run.code, 0, run.err)
        self.assertIn("- 第二点", run.out)
        self.assertEqual(len(run.site.requests("GET /digest/j-1")), 3)

    @each_client
    def test_refusals(self, path):
        for status, code in ((401, 3), (402, 4), (422, 5), (429, 6), (500, 1)):
            with self.subTest(status):
                run = Run(path, {"POST /device/code": CODE, "POST /digest": (status, {"error": "the reason"})}, LINK)
                self.assertEqual(run.code, code, run.err)

    @each_client
    def test_the_sign_in_being_down_does_not_stop_the_look(self, path):
        run = Run(path, {"POST /device/code": (503, {}), "POST /digest": LOOK}, LINK)
        self.assertEqual(run.code, 0, run.err)
        self.assertIn("- 第一点", run.out)

    @each_client
    def test_what_needs_a_key_says_so(self, path):
        run = Run(path, {"POST /device/code": CODE}, "--job-id", "j-1")
        self.assertEqual(run.code, 2)
        self.assertIn("--login", run.err)

    @each_client
    def test_sign_in(self, path):
        waiting, key = (400, {"error": "authorization_pending"}), (200, {"api_key": "ld_test_new", "credits_left": 5})
        run = Run(path, {"POST /device/code": CODE, "POST /device/token": [waiting, key]}, "--login")
        self.assertEqual(run.code, 0, run.err)
        self.assertEqual(run.kept["KEY_FILE"][0]["api_key"], "ld_test_new")
        if os.name == "posix":
            self.assertEqual(run.kept["KEY_FILE"][1], 0o600)
        self.assertNotIn("START_FILE", run.kept)
        self.assertNotIn("ld_test_new", run.out + run.err)
        run = Run(path, {"POST /device/code": CODE, "POST /device/token": waiting}, "--login")
        self.assertEqual(run.code, 8, run.err)
        self.assertIn("START_FILE", run.kept)
        run = Run(path, {"POST /device/code": CODE, "POST /device/token": (400, {"error": "access_denied"})}, "--login")
        self.assertEqual(run.code, 3)
        self.assertEqual(run.kept, {})


class WithAKey(unittest.TestCase):
    @each_client
    def test_a_read(self, path):
        run = Run(path, {"POST /digest": READ}, LINK, key="ld_test_1")
        self.assertEqual((run.code, run.out), (0, READ[1]["raw_markdown"] + "\n"), run.err)
        headers, body = run.sent()
        self.assertEqual(headers["Authorization"], "Bearer ld_test_1")
        self.assertEqual(body, {"url": LINK, "format": "json"})
        self.assertEqual(run.site.requests("POST /device/code"), [])

    @each_client
    def test_as_json(self, path):
        run = Run(path, {"POST /digest": READ}, LINK, "--format", "json", key="ld_test_1")
        answer = json.loads(run.out)
        self.assertEqual((run.code, answer["title"]), (0, "一条视频"))
        self.assertNotIn("raw_markdown", answer)

    @each_client
    def test_a_long_read(self, path):
        run = Run(path, {"POST /digest": JOB, "GET /digest/j-1": [BUSY, (503, {}), BUSY, READ]}, LINK, key="ld_test_1")
        self.assertEqual(run.code, 0, run.err)
        self.assertIn("第一句", run.out)
        run = Run(path, {"GET /digest/j-1": READ}, "--job-id", "j-1", key="ld_test_1")
        self.assertEqual(run.code, 0, run.err)
        self.assertEqual(run.site.requests("POST /digest"), [])
        run = Run(path, {"POST /digest": JOB, "GET /digest/j-1": BUSY}, LINK, "--timeout", "40", key="ld_test_1")
        self.assertEqual(run.code, 7)
        self.assertIn("--job-id j-1", run.err)

    @each_client
    def test_refusals(self, path):
        for status, answer, code, said in (
            (400, {"error": "not a link"}, 2, "not a link"),
            (401, {"error": "bad key"}, 3, "bad key"),
            (402, {"error": "too few", "error_code": "quota_exceeded", "buy_url": "https://example.com/buy"}, 4, "https://example.com/buy"),
            (402, {"error": "too long", "error_code": "media_too_long"}, 4, "--partial-ok"),
            (422, {"error": "deleted"}, 5, "deleted"),
            (429, {"error": "slow down"}, 6, "slow down"),
            (429, {"error": "cap", "error_code": "quota_exceeded"}, 6, "cap"),
            (500, {"error": "oops"}, 1, "oops"),
        ):
            with self.subTest(status, answer=answer.get("error_code")):
                run = Run(path, {"POST /digest": (status, answer)}, LINK, key="ld_test_1")
                self.assertEqual(run.code, code, run.err)
                self.assertIn(said, run.err)
                self.assertEqual(run.out, "")

    @each_client
    def test_options_reach_the_request(self, path):
        options = {"--breakdown": ("breakdown", True), "--partial-ok": ("partial_ok", True), "--insight": ("insight", True),
                   "--translate-to": ("translate_to", "en"), "--max-credits": ("max_credits", 5), "--depth": ("depth", "transcript"),
                   "--ask": ("ask", "多少钱？")}
        source = path.read_text(encoding="utf-8")
        arguments, wanted = [], {"url": LINK, "format": "json"}
        for option, (name, value) in options.items():
            if 'add_argument("%s"' % option in source:
                arguments += [option] + ([] if value is True else [str(value)])
                wanted[name] = value
        self.assertGreaterEqual(len(wanted), 7)
        run = Run(path, {"POST /digest": READ}, LINK, *arguments, key="ld_test_1")
        self.assertEqual((run.code, run.sent()[1]), (0, wanted), run.err)

    @each_client
    def test_a_shared_text_from_standard_input(self, path):
        run = Run(path, {"POST /digest": READ}, "-", key="ld_test_1", stdin="看看这条 " + LINK + " 复制打开\n")
        self.assertEqual((run.code, run.sent()[1]["url"]), (0, "看看这条 " + LINK + " 复制打开"))

    @each_client
    def test_a_saved_key(self, path):
        run = Run(path, {"POST /digest": READ}, LINK, saved="ld_test_saved")
        self.assertEqual((run.code, run.sent()[0]["Authorization"]), (0, "Bearer ld_test_saved"), run.err)
        self.assertIn("KEY_FILE", run.kept)
        run = Run(path, {"POST /digest": (401, {"error": "revoked"})}, LINK, saved="ld_test_saved")
        self.assertEqual(run.code, 3)
        self.assertNotIn("KEY_FILE", run.kept)


if __name__ == "__main__":
    unittest.main()
