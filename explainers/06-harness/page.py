"""Watch the harness at work: python page.py, then open http://localhost:8080.

    AI="ollama run qwen3" python page.py          runs the model
    python page.py kept/check.json                shows a run again that was kept, without any AI
"""
import csv, json, shutil, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import harness

HERE = Path(__file__).parent
JOB, RIGHT = HERE / "jobs/bills", json.loads((HERE / "right.json").read_text())
now = {"steps": [], "busy": False}


def marked(text):
    """Every bill against the right table. Only you see this; the AI and the check do not."""
    rows = {r[0]: r for r in csv.reader(text.splitlines()) if len(r) == 4}
    total = rows.pop("TOTAL", None)
    out = []
    for number, t in sorted(RIGHT.items(), key=lambda x: (x[1]["date"], x[0])):
        r = rows.get(number)
        try:
            good = bool(r) and r[1] == t["date"] and round(float(r[3]) * 100) == t["cents"]
        except ValueError:
            good = False
        out.append([number, r[1][5:] if r else "", r[3] if r else "", "right" if good else "wrong" if r else "missing"])
    return out, total[3] if total else ""


def step(kind, head, more="", table=None):
    now["steps"].append({"kind": kind, "head": head, "more": more, "table": table})


def work(way):
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp) / "bills"
        shutil.copytree(JOB, job)
        table = job / "files/bills.csv"
        table.unlink(missing_ok=True)
        if way == "chat":
            task = (job / "task.md").read_text()
            step("you", "Do the bills", task)
            step("ai", "AI", harness.ask(task).strip())
        elif way == "paste":
            files = sorted((job / "files").glob("bill-*.txt"))
            step("you", "Do the bills. Here are all 25 of them.")
            answer = harness.ask((job / "task.md").read_text() + "\n\nAnswer with the text of bills.csv only.\n\n" + "\n\n".join(f"--- {p.name}\n{p.read_text()}" for p in files))
            step("ai", "AI: Here is your table", "", marked(answer))
        else:
            def say(line):
                line = line.strip()
                kind = "check" if line.startswith("check:") else "end" if line.startswith(("finished", "stopped")) else "ai"
                head, _, more = line.partition("AI asks: ")[2].partition(" ") if "AI asks: " in line else line.partition(":" if kind == "check" else "\0")
                step(kind, head or line, more.strip(), marked(table.read_text()) if table.exists() else None)
            harness.run(job, checked=way == "check", say=say)
    now["busy"] = False
    kept = HERE / "kept"
    kept.mkdir(exist_ok=True)
    (kept / f"{way}.json").write_text(json.dumps(now["steps"], indent=1))


def again(file):
    for s in json.loads(Path(file).read_text()):
        time.sleep(0.9)
        now["steps"].append(s)
    now["busy"] = False


PAGE = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>A small harness</title><style>
*{box-sizing:border-box}body{margin:0;background:#141b3c;color:#f7f8ff;font:28px/1.3 system-ui;padding:26px 44px}
header{display:flex;align-items:center;gap:16px;margin-bottom:22px}h1{font-size:46px;letter-spacing:-1px;margin:0 auto 0 0}
button{font:inherit;color:inherit;background:#253160;border:2px solid #576395;border-radius:14px;padding:10px 24px;cursor:pointer}button:hover,button.on{border-color:#ffcb3d}button.on{background:#ffcb3d;color:#141b3c;font-weight:700}
main{display:grid;grid-template-columns:330px 1fr 610px;gap:28px}h2{font-size:28px;margin:0 0 12px;color:#a9b3dc;font-weight:600}
#pile{display:grid;grid-template-columns:repeat(5,1fr);gap:9px}#pile div{background:#f7f8ff;color:#141b3c;border-radius:5px;height:78px;font:7px/1.25 ui-monospace,monospace;padding:6px 5px;overflow:hidden;white-space:pre;opacity:.32;transition:opacity .3s}#pile div.read{opacity:1}
#one{margin-top:18px;background:#f7f8ff;color:#141b3c;border-radius:10px;padding:16px 18px;font:19px/1.45 ui-monospace,monospace;white-space:pre;overflow:hidden}
#log{display:grid;gap:12px;align-content:start}#log div{background:#1e2752;border-radius:16px;padding:14px 22px;border-left:8px solid #8fb4ff}#log b{font-size:32px}#log p{margin:4px 0 0;white-space:pre-line;color:#cdd5f5;overflow-wrap:anywhere;font-size:25px}
#log .you{border-color:#f7f8ff}#log .check{border-color:#e5402a;background:#3a2140}#log .end{border-color:#58d3a0}#log .old p{display:none}
table{border-collapse:collapse;width:100%;font:24px/1 ui-monospace,monospace}td{padding:4px 10px;border-bottom:1px solid #2d3868;height:33px}td:nth-child(3){text-align:right}.missing td,.wrong td{background:#e5402a;color:#fff}.none td{color:#4b588f}
#sum{font-size:30px;margin:12px 0 0;font-weight:700}#sum b{color:#ffcb3d}
</style><header><h1>A small harness</h1><button data-w=chat>Only ask</button><button data-w=paste>Paste them in</button><button data-w=tools>Tools</button><button data-w=check>Tools + check</button></header>
<main><section><h2>25 bills</h2><div id=pile></div><div id=one></div></section><section><h2 id=what>What happens</h2><div id=log></div></section><section><h2>bills.csv, compared with the right one</h2><table id=t></table><p id=sum></p></section></main>
<script>
const $=s=>document.querySelector(s),B=BILLS,N=NUMBERS,SUM=TOTALSUM;let seen=-1;
$('#pile').innerHTML=B.map(b=>'<div></div>').join('');[...$('#pile').children].forEach((d,i)=>d.textContent=B[i]);$('#one').textContent=B[4];
const words={list:'Show me the file names',read:'Read these files',write:'Write bills.csv',done:'I am done'};
function table(T){const R=T?T[0]:N.map(n=>[n,'','','none']);$('#t').innerHTML=R.map(r=>`<tr class="${r[3]}"><td>${r[0]}<td>${r[1]}<td>${r[3]=='missing'?'missing':r[2]}`).join('');const bad=R.filter(r=>r[3]=='wrong'||r[3]=='missing').length;$('#sum').innerHTML=T?(bad?`<b>${bad}</b> of 24 not right`:'All 24 right')+`, total ${T[1]||'none'}${T[1]==SUM?'':', should be '+SUM}`:''}
function show(s){if(s.steps.length==seen)return;seen=s.steps.length;const L=s.steps.slice(-7);$('#log').innerHTML='';let T=null,read=false;s.steps.forEach(x=>{if(x.table)T=x.table;if(x.head=='read'||x.head.includes('all 25'))read=true});
L.forEach((x,i)=>{const d=document.createElement('div');d.className=x.kind+(i<L.length-3&&x.kind!='check'?' old':'');const b=document.createElement('b'),p=document.createElement('p');b.textContent=x.kind=='ai'&&words[x.head]?'AI: '+words[x.head]:x.kind=='check'?'Check: not finished':x.kind=='end'?x.head[0].toUpperCase()+x.head.slice(1):x.head;
let m=x.more||'';if(x.head=='read')m='';p.textContent=m;d.append(b);if(m&&x.head!='write')d.append(p);$('#log').append(d)});[...$('#pile').children].forEach(d=>d.className=read?'read':'');table(T)}
async function look(){const s=await(await fetch('/state')).json();show(s)}
document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{document.querySelectorAll('button').forEach(x=>x.className=x==b?'on':'');seen=-1;await fetch('/run?'+b.dataset.w,{method:'POST'});look()});table(null);setInterval(look,300);
</script>"""


class Site(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def give(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        if self.path == "/state":
            return self.give(json.dumps(now), "application/json")
        bills = [p.read_text() for p in sorted((JOB / "files").glob("bill-*.txt"))]
        order = [n for n, _ in sorted(RIGHT.items(), key=lambda x: (x[1]["date"], x[0]))]
        self.give(PAGE.replace("BILLS", json.dumps(bills)).replace("NUMBERS", json.dumps(order)).replace("TOTALSUM", json.dumps(f"{sum(t['cents'] for t in RIGHT.values()) / 100:.2f}")), "text/html; charset=utf-8")

    def do_POST(self):
        way = self.path.partition("?")[2]
        if not now["busy"] and way in ("chat", "paste", "tools", "check"):
            now.update(steps=[], busy=True)
            kept = Path(sys.argv[1]) if len(sys.argv) > 1 else None
            threading.Thread(target=again if kept else work, args=(kept.with_name(way + ".json") if kept else way,), daemon=True).start()
        self.give("{}", "application/json")


if __name__ == "__main__":
    print("Open http://localhost:8080 in your browser. Ctrl+C stops it.")
    HTTPServer(("127.0.0.1", int(__import__("os").environ.get("PORT", 8080))), Site).serve_forever()
