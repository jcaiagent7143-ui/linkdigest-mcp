"""The DeepSeek Harness plugin: what the app reads before it runs anything, and what the plugin then registers.

A stand-in for the app's context takes the calls (`mcpManager.register`, `systemPrompt.section`, `mcpAccounts.register`);
nothing is installed and nothing goes over the network. Needs Node.js for the parts that run the plugin.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = json.loads((ROOT / "package.json").read_text("utf-8"))
ADD = "dsh plugin --profile web add github:jcaiagent7143-ui/linkdigest-mcp"

RUN = """
const plugin = await import(process.argv[2])
const seen = { name: plugin.name, inject: plugin.inject, servers: {}, sections: [], accounts: [], waited: [] }
const ctx = {
  mcpManager: { register: (name, entry) => { seen.servers[name] = entry; return () => {} } },
  mcpAccounts: { register: (r) => { seen.accounts.push(r); return () => {} } },
  systemPrompt: { getSectionOrder: (n) => `order of ${n}`, section: (s) => { seen.sections.push(s) } },
  effect: (run) => { run() },
  inject: (names, run) => { seen.waited.push(names); run(ctx) },
}
plugin.apply(ctx)
console.log(JSON.stringify(seen))
"""


def packed() -> list[str]:
    """The files npm (and pnpm, for a GitHub install) puts into the package."""
    out = subprocess.run(["npm", "pack", "--dry-run", "--json", "--offline"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [f["path"] for f in json.loads(out)[0]["files"]]


def leaves(node, path=""):
    if isinstance(node, dict) and "en" in node:
        yield path, node
    else:
        for k, v in node.items():
            yield from leaves(v, f"{path}.{k}" if path else k)


class Manifest(unittest.TestCase):
    def test_the_row_names_the_package(self):
        rows = [l.strip() for l in (ROOT / "cordis.patch.yml").read_text("utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
        self.assertEqual(rows, ["- insert:", "- id: mcp-linkdigest", f"name: {PACKAGE['name']}"])
        self.assertEqual(PACKAGE["dsh"]["bundle"]["patch"], "./cordis.patch.yml")

    def test_the_app_version_stands_where_the_app_reads_it(self):
        self.assertRegex(PACKAGE["engines"]["dsh"], r"^>=\d+\.\d+\.\d+")
        self.assertNotIn("engines", PACKAGE["dsh"])

    def test_every_file_it_names_is_there(self):
        for target in [PACKAGE["icon"], PACKAGE["main"], *PACKAGE["exports"].values()]:
            if "*" not in target:
                self.assertTrue((ROOT / target).is_file(), target)
        self.assertLess((ROOT / PACKAGE["icon"]).stat().st_size, 256 * 1024)

    def test_title_text_and_details_page_in_both_languages(self):
        for lang in ("en", "zh"):
            meta = json.loads((ROOT / "locale" / f"{lang}.json").read_text("utf-8"))["meta"]
            self.assertEqual(meta["title"], "LinkDigest")
            self.assertTrue(meta["description"].strip())
            page = (ROOT / meta["detail"]).read_text("utf-8")
            self.assertRegex(meta["detail"], r"^[\w.-]+(/[\w.-]+)*\.md$")
            self.assertIn("support@linkdigest.dev", page)
            for link in re.findall(r"\]\((https?://[^)]+)\)", page):
                self.assertTrue(link.startswith("https://linkdigest.dev/"), link)

    @unittest.skipUnless(shutil.which("npm"), "npm is not here")
    def test_the_package_carries_what_the_plugin_needs(self):
        files = packed()
        for need in ["package.json", "cordis.patch.yml", "dsh/index.js", "dsh/copy.js", "dsh/DETAIL.md", "dsh/DETAIL.zh.md", "locale/en.json", "locale/zh.json", "assets/logo.svg"]:
            self.assertIn(need, files)
        self.assertFalse([f for f in files if f.startswith(("tests/", "explainers/", "benchmark/", "python/"))])


@unittest.skipUnless(shutil.which("node"), "Node.js is not here")
class Plugin(unittest.TestCase):
    def run_it(self, key=None):
        env = {k: v for k, v in os.environ.items() if k != "LINKDIGEST_API_KEY"}
        if key is not None:
            env["LINKDIGEST_API_KEY"] = key
        with tempfile.TemporaryDirectory() as box:
            script = Path(box) / "run.mjs"
            script.write_text(RUN, "utf-8")
            out = subprocess.run(["node", str(script), (ROOT / PACKAGE["main"]).as_uri()], capture_output=True, text=True, env=env, cwd=box)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_without_a_key_the_app_signs_in(self):
        got = self.run_it()
        self.assertEqual(got["inject"], ["mcpManager", "systemPrompt"])
        entry = got["servers"]["linkdigest"]
        self.assertEqual(entry["url"], "https://linkdigest.dev/mcp/oauth")
        self.assertEqual(entry["transport"], "streamable-http")
        self.assertEqual(entry["oauth"], {"credentialKey": "mcp-client/linkdigest"})
        self.assertNotIn("headers", entry)
        self.assertEqual(entry["toolLoading"], "eager")
        self.assertGreaterEqual(entry["toolCallTimeoutMs"], 120_000)
        self.assertEqual(got["waited"], [["mcpAccounts"]])
        self.assertEqual([(a["server"], a["packageName"]) for a in got["accounts"]], [("linkdigest", PACKAGE["name"])])
        self.assertIn("LinkDigest plugin page", got["sections"][0]["text"])

    def test_with_a_key_it_uses_the_key_and_never_shows_it(self):
        got = self.run_it(key="ld_live_example")
        entry = got["servers"]["linkdigest"]
        self.assertEqual(entry["url"], "https://linkdigest.dev/mcp")
        self.assertEqual(entry["headers"], {"Authorization": "Bearer ${credential:LINKDIGEST_API_KEY}"})
        self.assertNotIn("oauth", entry)
        self.assertEqual(got["accounts"], [])
        self.assertNotIn("ld_live_example", json.dumps(got))

    def test_an_empty_key_is_no_key(self):
        self.assertIn("oauth", self.run_it(key="  ")["servers"]["linkdigest"])

    def test_every_line_of_the_account_is_said_in_english_and_chinese(self):
        copy = self.run_it()["accounts"][0]["copy"]
        lines = dict(leaves(copy))
        self.assertEqual(
            sorted(lines),
            sorted(["title", "connect", "activation.title", "activation.body", "signOut.title", "signOut.body", "notice.connected", "notice.signedOut"]
                   + [f"detail.{k}" for k in ("disconnected", "waitingBrowser", "authorizing", "connecting", "connected", "rejected", "scope")]),
        )
        for path, said in lines.items():
            for lang in ("en", "zh", "ja"):
                self.assertTrue(said.get(lang, "").strip(), f"{path} {lang}")

    @unittest.skipUnless(shutil.which("npm"), "npm is not here")
    def test_it_loads_by_name_from_the_packed_files_alone(self):
        with tempfile.TemporaryDirectory() as box:
            home = Path(box) / "node_modules" / PACKAGE["name"]
            for f in packed():
                (home / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / f, home / f)
            script = Path(box) / "run.mjs"
            script.write_text(RUN + f"""
for (const part of ['locale/en.json', 'locale/zh.json', 'icon', 'package.json', 'cordis.patch.yml']) import.meta.resolve('{PACKAGE["name"]}/' + part)
""", "utf-8")
            env = {k: v for k, v in os.environ.items() if k != "LINKDIGEST_API_KEY"}
            out = subprocess.run(["node", str(script), PACKAGE["name"]], capture_output=True, text=True, env=env, cwd=box)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("linkdigest", json.loads(out.stdout)["servers"])


class Readme(unittest.TestCase):
    def test_both_pages_say_how_to_add_the_plugin(self):
        """The line stands near the top, before the installs of the SDK and the skills."""
        for page in ("README.md", "README.zh-CN.md"):
            text = (ROOT / page).read_text("utf-8")
            self.assertIn(f"```bash\n{ADD}\n```", text, page)
            self.assertLess(text.index(ADD), text.index("npx skills add"), page)


if __name__ == "__main__":
    unittest.main()
