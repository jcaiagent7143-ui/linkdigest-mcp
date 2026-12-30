"""One booking page, one order, three ways for an AI to do it.

    python3 use.py eyes      looks at a picture of the screen and clicks at x, y
    python3 use.py labels    gets the list of buttons and boxes instead, and picks a number
    python3 use.py door      gets the page's own address (its API) and writes one request
    python3 use.py eyes 7    another page: 7 mixes the blocks and the order anew      (SHOW=1 in front: watch it work)
    python3 use.py eyes 7 check   the same, but code looks at the page before it believes "done"

The loop is the same for the first two: look, choose ONE action, do it, look again.
"""
import json, os, pathlib, random, re, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
MOST = 15                                    # an agent without a stop is a bill without an end


def ask(text, picture=""):
    """The model. Everything it knows is in this text and this one picture."""
    return subprocess.run(["sh", str(HERE / "ai.sh")], input=text, capture_output=True, text=True, timeout=180,
                          env={**os.environ, "IMAGE": picture}).stdout.strip()


def order(seed):
    r = random.Random(seed)
    times = ["17:30", "18:00", "18:30", "19:00", "19:30", "20:00", "20:30", "21:00"]
    want = dict(day=r.choice(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]), people=str(r.randint(1, 6)), time=r.choice(times), name=r.choice(["Ana", "Ben", "Mei", "Omar", "Lucy"]))
    return want, r.sample([t for t in times if t != want["time"]], 2)


# ---------- the loop ----------
ACTIONS = {"eyes": '{"click": [x, y], "on": "what it is"} for a click on the picture (1280 wide, 800 high)',
           "labels": '{"click": number, "on": "what it is"} for a click on one of the things in the list'}


def agent(page, job, way, check):
    did = []
    for look in range(1, MOST + 1):
        picture, seen = "", ""
        if way == "eyes":
            picture = f"/tmp/look-{os.getpid()}.png"; page.screenshot(path=picture)
        else:
            seen = "What is on the page now:\n" + labels(page) + "\n\n"
        said = ask(f"You use a web page for somebody. The job: {job}\n\n{seen}What you did so far: {json.dumps(did)}\n\n"
                   f"Answer with one line of JSON, the NEXT single action: {ACTIONS[way]}, or "
                   '{"type": "text"} for typing into the box you clicked last, or {"done": true} when the page itself says that it is booked.', picture)
        found = re.search(r"\{.*\}", said, re.S)
        try: act = json.loads(found[0])
        except Exception: act = {"unclear": said[:80]}
        print(f"  look {look:2}  {json.dumps(act)}", flush=True)
        did.append(act)
        if act.get("done"):
            # "Done" from the model is a claim. With `check`, code reads the page before it believes that.
            proof = page.locator("#said").text_content()
            if not check or proof.startswith("Booked"): return look, did
            did[-1] = {"done": "no. The page does not say Booked. " + (f"It says: {proof}" if proof else "It says nothing yet.")}; continue
        if "type" in act: page.keyboard.type(str(act["type"]))
        elif "click" in act:
            if way == "eyes": page.mouse.click(*act["click"])
            else: page.evaluate("n => { const e = document.querySelector(`[data-n='${n}']`); e?.focus(); e?.click() }", act["click"])
        page.wait_for_timeout(250)
    return MOST, did


def labels(page):
    """The same page as words: every button and box you can reach, with a number. Real agents take this from the tree made for blind people."""
    return page.evaluate("""() => { const top = document.getElementById("pop") || document.body;
      const say = (e, i) => { e.dataset.n = i + 1; return `${i + 1}. ` + (e.tagName == "INPUT" ? `box "${e.ariaLabel}", holds "${e.value}"` : `button "${e.textContent}"`)
        + (e.disabled ? " (off)" : "") + (e.classList.contains("on") ? " (chosen)" : "") };
      return [...top.querySelectorAll("button, input")].map(say).join("\\n") + "\\nText: " + (top == document.body ? document.getElementById("said").textContent : top.innerText.split("\\n")[0]) }""")


def door(job, base):
    said = ask(f'The job: {job}\n\nThe café takes bookings at POST {base}/book with JSON like {{"day": "Mon", "people": "1", "time": "17:30", "name": "..."}}. '
               "Answer with the JSON to send, nothing else.")
    body = re.search(r"\{.*\}", said, re.S)[0]; print("  sends  ", body, flush=True)
    return json.load(urllib.request.urlopen(urllib.request.Request(base + "/book", body.encode())))


# ---------- the café ----------
def cafe():
    got = []
    class Page(BaseHTTPRequestHandler):
        def out(self, kind, data): self.send_response(200); self.send_header("Content-Type", kind); self.end_headers(); self.wfile.write(data)
        def do_GET(self): self.out("text/html", (HERE / "page.html").read_bytes())
        def do_POST(self):
            got.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); b = got[-1]
            self.out("application/json", json.dumps({"said": f"Booked: {b['day']} {b['time']}, {b['people']} people, {b['name']}."}).encode())
        def log_message(self, *a): pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Page); threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}", got


def run(way, seed, check=False):
    want, sold = order(seed); base, got = cafe()
    job = f"book a table at the Blue Door Café for {want['name']}: {want['day']}, {want['time']}, {want['people']} {'person' if want['people'] == '1' else 'people'}. No letters by mail."
    print(f"{way}: {job}"); began = time.time(); looks, did = 1, []
    if way == "door": door(job, base)
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=not os.environ.get("SHOW")); page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.goto(f"{base}/?seed={seed}&sold={','.join(sold)}"); looks, did = agent(page, job, way, check); browser.close()
    right = len(got) == 1 and got[0] == want
    print(f"  {'RIGHT' if right else 'WRONG'}: {got or 'nothing booked'}  ({looks} looks, {time.time() - began:.0f} s)")
    return dict(way=way + ("+check" if check else ""), seed=seed, right=right, looks=looks, seconds=round(time.time() - began, 1), want=want, got=got, did=did)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "eyes", int(sys.argv[2]) if len(sys.argv) > 2 else 1, "check" in sys.argv)
