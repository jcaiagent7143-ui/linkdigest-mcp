"""python page.py [port]. All requests stay on the loopback interface."""
import html
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from model import CLUES, DEMO, DEVICES, Reader, inspect, load, parse, torch

torch.manual_seed(0)
fresh, trained = Reader().eval(), load()


def draft(notes):
    rows = []
    for line in notes.strip().splitlines():
        if not line.strip():
            continue
        room, _, note = line.partition("|")
        if not room.strip() or not note.strip():
            raise ValueError("Each line needs a room | note")
        words = parse(note)
        names = list(dict.fromkeys(w for w in words if w in DEVICES))
        if len(names) < 2 or "it" not in words or words[-1] not in CLUES[:6]:
            raise ValueError("Use a pair of devices and end with It + a symptom.")
        rows.append(dict(room=room.strip(), note=note.strip(), names=names, symptom=words[-1],
                         guess=inspect(trained, note)["answer"]))
    if not rows:
        raise ValueError("Add a repair note.")
    return rows


def document(rows, choices):
    if len(rows) != len(choices) or any(c not in r["names"] for r, c in zip(rows, choices)):
        raise ValueError("Confirm a device from each note.")
    page = ('<!doctype html><meta charset=utf-8><title>Repair list</title>'
            '<style>body{background:#141b3c;color:white;font:38px system-ui;margin:36px}'
            'h1,b{color:#ffcb3d}p{border-bottom:2px solid #586186;padding-bottom:18px}</style>'
            '<h1>Repair list</h1>')
    for row, choice in zip(rows, choices):
        page += f'<p>{html.escape(row["room"])} &nbsp; / &nbsp; <b>{choice}</b> {row["symptom"]}.</p>'
    return page


def run(data):
    if "notes" in data:
        rows = draft(data["notes"])
        if "choices" in data:
            return {"file": document(rows, data["choices"])}
        return {"rows": rows}
    return inspect(fresh if data.get("fresh") else trained, data["text"],
                   int(data.get("ask", -1)), int(data.get("block", -1)), float(data.get("sharp", 1)))


HTML = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1"><title>What does it mean?</title>
<style>
*{box-sizing:border-box}body{background:#141b3c;color:#f7f8ff;font:28px/1.3 system-ui,sans-serif;
margin:0 auto;padding:36px 4vw;max-width:1920px;--gold:#ffcb3d;--panel:#1e2752;--rim:#525e91}
header,form,.row,nav{display:flex;align-items:center;gap:20px;flex-wrap:wrap}
header{justify-content:space-between;margin-bottom:30px}
h1{margin:0;font-size:50px;letter-spacing:-1px}h1 span,strong,a,#error{color:var(--gold)}
input,button,textarea,select,a{font:inherit;color:inherit;border:2px solid var(--rim);
border-radius:14px;padding:14px 22px;background:var(--panel);min-width:0}
button,a,select,input[type=range],label{cursor:pointer}
button:hover,:focus-visible{outline:3px solid white;outline-offset:3px}
[aria-pressed=true],.action{background:var(--gold);color:#141b3c;border-color:var(--gold);font-weight:750}
#words{flex:1;font-size:38px}#go{font-size:38px;padding-inline:48px}
#stats{margin:30px 0 20px;justify-content:space-between}
#tiles{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0 28px}
.tile{flex:1 0 152px;max-width:250px;padding:12px 4px 18px;position:relative;overflow:hidden}
.tile b,.tile span{display:block}.tile b{font-size:32px}.tile strong{font-size:38px}
.tile span,summary,#hint{font-size:26px;color:#c4cbe9}
.tile i{display:block;position:absolute;bottom:0;left:0;background:var(--gold);height:11px}
.tile.active{border:4px solid var(--gold);background:#353b56}
.tile:disabled{opacity:.52;cursor:default}
#lower{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.panel{border-radius:22px;background:var(--panel);padding:26px 36px}
#answer{font-size:80px;font-weight:800;line-height:1.2;color:var(--gold)}
#change{font-size:32px}#sharp{display:block;width:100%;margin:14px 0 24px;accent-color:var(--gold);padding:0;height:30px}
#sharp::-webkit-slider-thumb{width:26px;height:26px}
#block{width:31px;height:31px;accent-color:var(--gold)}#target{max-width:100%}
details,#error,#hint,#review,.job,#result{margin:20px 0}summary{cursor:pointer}
textarea{font-size:30px;width:100%;display:block;margin-bottom:18px}
.job{display:grid;grid-template-columns:1fr auto auto;gap:28px;align-items:center;padding:18px 24px}
#file{width:100%;height:560px;border:2px solid var(--rim);border-radius:20px}
#error{overflow-wrap:anywhere}#error:empty{display:none}
@media(max-width:1100px){#lower,.job{grid-template-columns:1fr}.tile{flex-grow:1}#answer{font-size:56px}
#words{flex-basis:100%;font-size:30px}.panel{padding:20px}body{padding:20px}}
</style>
<header><h1>What does <span>“it”</span> mean?</h1><nav>
<button id=lab aria-pressed=true>Explore</button><button id=jobs>Repair list</button></nav></header>
<div id=error role=alert></div>
<main id=explore>
<form id=query><input id=words aria-label="Repair note" value="DEMO_NOTE" autocomplete=off spellcheck=false>
<button class=action id=go>Ask</button></form>
<section id=live hidden>
<div id=stats class=row><div><strong id=who></strong> asks &nbsp; / &nbsp; Click a word to ask from there</div>
<select id=state aria-label="Training"><option value=trained>After training</option><option value=fresh>Before training</option></select></div>
<div id=tiles></div>
<div id=lower>
<div class=panel aria-live=polite><div id=kind></div><div id=answer></div><div id=change></div></div>
<div class=panel><label for=sharp>Sharpness &nbsp; <strong id=value></strong></label>
<input id=sharp type=range min=0 max=2 step=0.25 value=1>
<div class=row><label><input id=block type=checkbox> Block this word</label>
<select id=target aria-label="Word to block"></select></div></div></div>
<div id=hint>Each bar shows a share of the message mix. Percentages are rounded.</div></section>
<details id=help><summary>Words to try</summary>
<p>Use a lamp, bulb, sign, light, beacon or spotlight with a speaker, radio, mic, amp, buzzer or horn.</p>
<p>The lamp is above the speaker. It flickers / flashes / dims / crackles / hisses / pops. Or end with “It is higher” or “It is lower”.</p></details>
</main>
<section id=work hidden><div id=editor>
<label for=notes>One line per room &nbsp; / &nbsp; Room | Note</label>
<textarea id=notes rows=5 placeholder="Hall | The lamp is above the speaker. It flickers."></textarea>
<button class=action id=draft>Read notes</button>
<div id=review></div><button id=open class=action hidden>Open repair list</button></div>
<div id=result hidden><div class=row><button id=edit>Back to notes</button>
<a id=save download="repair-list.html" class=action>Save repair list</a></div>
<iframe id=file sandbox title="Reviewed repair list"></iframe></div></section>
<script>
const $=id=>document.getElementById(id), set=(id,s)=>$(id).textContent=s;
let busy=false, serial=0, current=null, url;
function reset(){serial++;busy=false;set('error','')}
async function request(data,done){
 const n=++serial;busy=true;set('error','');
 try{
  const r=await fetch('/run',{method:'POST',body:JSON.stringify(data)});
  const d=await r.json();if(n!==serial)return;
  if(d.error)throw Error(d.error);done(d)
 }catch(e){if(n===serial)set('error',e.message)}
 finally{if(n===serial)busy=false}
}
function ask(i=-1,block=-1){
 request({text:$('words').value,ask:i,block,sharp:+$('sharp').value,fresh:$('state').value==='fresh'},render)
}
function render(d){
 const target=$('target'), keep=current && current.ask===d.ask ? target.value : '';
 current=d;$('live').hidden=false;set('who',d.words[d.ask]);set('value',d.sharp+'×');
 set('answer',d.answer);set('kind',d.ask<d.words.length-1?'Earlier word · untrained guess':
 $('state').value==='fresh'?'Untrained guess':'“It” could mean');
 set('change',d.block<0?'':d.before+' → '+d.answer+(d.before===d.answer?' · unchanged':' · changed'));
 $('tiles').replaceChildren();target.replaceChildren();
 d.words.forEach((w,i)=>{
  const b=document.createElement('button'),s=d.shares[i];
  b.className='tile'+(i===d.ask?' active':'');b.id='w'+i;b.onclick=()=>ask(i);
  b.innerHTML='<b></b><strong></strong><span></span><i></i>';b.firstChild.textContent=w;
  b.children[1].textContent=s===undefined?'later':s>0&&s<.0005?'<0.1%':(s*100).toFixed(1)+'%';
  b.children[2].textContent=i>d.ask?'hidden':i===d.block?'blocked':'score '+d.scores[i].toFixed(2);
  b.lastChild.style.width=100*(s||0)+'%';$('tiles').append(b);
  if(i<=d.ask)target.add(new Option((i+1)+' · '+w,i))
 });
 const top=d.shares.indexOf(Math.max(...d.shares));
 target.value=d.block>=0?String(d.block):keep||String(top);
 $('block').checked=d.block>=0;$('block').disabled=d.ask===0
}
function update(){if(current)ask(current.ask,$('block').checked?+$('target').value:-1)}
$('query').onsubmit=e=>{e.preventDefault();current=null;$('live').hidden=true;ask()};
$('words').oninput=()=>{reset();current=null;$('live').hidden=true};
$('sharp').oninput=update;$('state').onchange=update;$('block').onchange=update;$('target').onchange=update;
for(const id of ['lab','jobs'])$(id).onclick=()=>{
 reset();$('explore').hidden=id==='jobs';$('work').hidden=id==='lab';
 for(const k of ['lab','jobs'])$(k).setAttribute('aria-pressed',k===id)
};
function clearRows(){reset();$('review').replaceChildren();$('open').hidden=true}
$('notes').oninput=clearRows;
$('draft').onclick=()=>{
 clearRows();request({notes:$('notes').value},d=>{
 d.rows.forEach((r,i)=>{
  const box=document.createElement('div'),choice=document.createElement('select');
  box.className='panel job';box.id='row'+i;choice.id='pick'+i;choice.setAttribute('aria-label','Confirm '+r.room);
  choice.add(new Option('Confirm device',''));r.names.forEach(w=>choice.add(new Option(w,w)));
  const note=document.createElement('div'),guess=document.createElement('strong');
  note.textContent=r.room+' | '+r.note;guess.textContent='Guess · '+r.guess;
  box.append(note,guess,choice);$('review').append(box)
 });$('open').hidden=false
 })
};
$('open').onclick=()=>request({notes:$('notes').value,choices:[...document.querySelectorAll('#review select')].map(e=>e.value)},d=>{
 if(url)URL.revokeObjectURL(url);
 url=URL.createObjectURL(new Blob([d.file],{type:'text/html;charset=utf-8'}));
 $('file').src=$('save').href=url;$('editor').hidden=true;$('result').hidden=false
});
$('edit').onclick=()=>{$('editor').hidden=false;$('result').hidden=true};
ask()
</script></html>""".replace("DEMO_NOTE", DEMO)


class Handler(BaseHTTPRequestHandler):
    def send(self, content, mime):
        body = content.encode()
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.send(HTML, "text/html")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/run":
            return self.send_error(404)
        size = int(self.headers.get("Content-Length", 0))
        if not 0 < size <= 32768:
            return self.send_error(413)
        try:
            result = run(json.loads(self.rfile.read(size)))
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
            result = {"error": str(error)}
        self.send(json.dumps(result), "application/json")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    with HTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"Open http://localhost:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
