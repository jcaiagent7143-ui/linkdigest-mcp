"""Local classroom. Run python page.py and open http://localhost:8080."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from random import Random
import sys

from next import again, hundred, names, settings, table, write
from stories import BRANCHES, NAMES, ROTA, opening, parse, sentence
from train import load

story, letters = load()


def run(data):
    action = data.get("action", "list")
    t, p = float(data.get("temp", 1)), float(data.get("p", 1))
    settings(t, p)
    rng = Random(data.get("seed"))
    if action == "hour":
        b = data["branch"]
        guess = table(story, opening(b), t, p, rng.random())["draw"]
        return dict(guess=guess, truth=ROTA[b], branch=b)
    if action in ("raw", "fresh"):
        start = data["start"].lower().strip()
        if not start or not any(n.startswith(start) for n in NAMES):
            raise ValueError("Start with M or a familiar beginning like Mi.")
        words, tries = names(letters, start, t, p, rng, action == "fresh")
        return dict(names=words, tries=tries, copies=[w in NAMES for w in words])
    text = data["text"]
    parts = parse(text)
    if action == "again":
        return dict(group=again(story, parts, t, p, rng))
    if action == "hundred":
        return dict(hits=hundred(story, parts, t, p, rng))
    if action in ("draw", "write"):
        length = 1 if action == "draw" else 20
        extra = write(story, parts, t, p, rng, length)[len(parts):]
        text = text.strip() + ("" if extra[0] in ".?" else " ") + sentence(extra)
        return dict(table(story, text, t, p), text=text, added=sentence(extra))
    return table(story, text, t, p)


PAGE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Next at the café</title>
<style>
*{box-sizing:border-box} [hidden]{display:none!important}
body{margin:0 auto;background:#141b3c;color:#f7f8ff;font:28px/1.28 system-ui;max-width:1920px;padding:28px 52px}
header,nav,.group,.row,label{display:flex;align-items:center;gap:18px}
header,label{justify-content:space-between} header{margin-bottom:20px}
h1{font-size:48px;letter-spacing:-1px;margin:0}b,output,h1{color:#ffcb3d}
button,textarea,input,select,a{font:inherit;color:inherit;accent-color:#ffcb3d}
button,select,a,input,textarea{background:#253160;border:2px solid #576395;border-radius:14px;padding:11px 22px}
button,a,select,input{cursor:pointer}button:hover,a:hover,button:focus-visible{border-color:#ffcb3d}
.active,button.primary{color:#141b3c;background:#ffcb3d;border-color:#ffcb3d;font-weight:700}
main{display:grid;grid-template-columns:minmax(0,1.23fr) minmax(0,1fr);gap:30px}
article,aside,.card{padding:22px 28px;border-radius:22px;background:#1e2752}
textarea{width:100%;height:140px;font-size:36px;resize:vertical;background:#101634}
nav{flex-wrap:wrap;margin:12px 0}label{font-size:32px;font-weight:600}
label input{width:48%;padding:0;height:42px}output{font-variant-numeric:tabular-nums}
aside{display:grid;gap:20px;background:none;padding:0;align-content:start}
.row{display:grid;grid-template-columns:22% 1fr 26%;height:51px;gap:10px;border-bottom:1px solid #44507a;font-variant-numeric:tabular-nums}
.row span:last-child{text-align:right}.row:first-child{color:#b9c3ea}
.track{display:flex;align-items:center;gap:12px}.track span{width:142px;text-align:right}
.track div{background:#35416f;height:15px;border-radius:12px;flex:1}
i{display:block;width:0;height:100%;background:#ffcb3d;border-radius:12px;transition:width .24s}
.off{color:#939bb6}.off i{background:#939bb6}
#out{font-size:32px;overflow-wrap:anywhere}#error{color:#ffcb3d}
.group>*{flex:1;min-width:0;background:#283566;border-radius:12px;padding:18px;font-size:30px}
.group{align-items:stretch;gap:10px}.group b{display:block;font-size:42px;margin-bottom:8px}
#board{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:16px 0}
#board button{padding:9px 4px;font-size:28px;overflow-wrap:anywhere}
#jobs input{width:135px}#hourResult,#summary,#practice{margin:12px 0}
#sign{border:0;width:100%;height:420px;margin-top:16px}
@media(max-width:1350px){main{grid-template-columns:1fr}body{padding:20px}header,label{flex-wrap:wrap}}
@media(max-width:780px){#board{grid-template-columns:repeat(2,1fr)}.group{flex-direction:column}article{overflow:auto}.row{min-width:660px}}
</style>
<header><h1>Next at the café</h1><nav><button id=lab class=active>Next piece</button>
<button id=jobsTab>Café sign</button></nav></header>
<main><article id=lesson>
<textarea id=words aria-label="Story" spellcheck=false>What did Mia order?</textarea>
<div id=practice></div><div class=row><span>Piece</span><span>Share in the draw</span><span>In practice</span></div>
<div id=rows></div></article>
<article id=jobs hidden>
<label>Branch <select id=branch>OPTIONS</select><button id=hour>Try an hour</button></label>
<div id=hourResult>Check the opening hour against the schedule.</div>
<button id=confirm hidden>Use schedule</button>
<nav>Start <input id=start aria-label="Name beginning" value=M maxlength=3>
<button id=raw>20 tries</button><button id=fresh>20 new names</button></nav>
<div id=summary>Choose a name for the door.</div><div id=board></div>
<nav><button class=primary id=open>Open sign</button><a id=save hidden download="cafe.html">Save sign</a></nav>
</article>
<aside><div class=card>
<label>Temperature <input id=temp type=range min=0 max=2 step=.1 value=1><output id=tv></output></label>
<label>Top-p <input id=p type=range min=0 max=1 step=.01 value=1><output id=pv></output></label>
</div><div class=card id=controls>
<nav><button class=primary id=draw>Draw one</button><button id=write>Write 20 pieces</button></nav>
<nav><button id=again>Again × 3</button><button id=hundred>100 draws</button><button id=reset>Reset</button></nav>
</div><div id=error role=alert></div><div class=card id=out aria-live=polite></div>
<iframe title="Opened sign" id=sign hidden></iframe></aside></main>
<script>
const $=id=>document.getElementById(id), w=$('words'), out=$('out')
let busy=false, serial=0, hour='', name='', url=''
const seed=new URLSearchParams(location.search).get('seed')
const pct=x=>x>0&&x<.00005?'<0.01%':x<1&&x>=.99995?'>99.99%':(100*x).toFixed(2)+'%'
for(let i=0;i<11;i++) $('rows').insertAdjacentHTML('beforeend',
 '<div class=row id=r'+i+'><span></span><div class=track><div><i></i></div><span></span></div><span></span></div>')
function bars(d){
 $('rows').hidden=false
 $('practice').textContent=d.total===1?'1 matching story':d.total?d.total+' matching stories':'No matching beginning in practice'
 d.rows.forEach((a,i)=>{
   let row=$('r'+i), [word,bar,truth]=row.children
   word.textContent=a.word
   bar.querySelector('i').style.width=a.share*100+'%'
   bar.lastChild.textContent=pct(a.share)
   truth.textContent=d.total?pct(a.count/d.total):'—'
   row.classList.toggle('off',a.share===0)
 })
}
function clearSign(){
 $('sign').hidden=$('save').hidden=true
 if(url) URL.revokeObjectURL(url)
 url=''
}
function clearHour(){
 clearSign(); hour=''; $('confirm').hidden=true; $('hourResult').textContent='Check the opening hour against the schedule.'
}
function clearNames(){
 clearSign(); name=''; $('board').replaceChildren(); $('summary').textContent='Choose a name for the door.'
}
function showNames(d){
 clearNames()
 $('summary').textContent=d.tries+' tries · '+new Set(d.names).size+' different · '+d.copies.filter(Boolean).length+' from practice'
 d.names.forEach((n,i)=>{
   const b=document.createElement('button')
   b.id='name'+i; b.textContent=n; b.title=d.copies[i]?'In practice':'Unseen in practice'
   b.onclick=()=>{clearSign(); name=n; for(let el of $('board').children)el.classList.toggle('active',b===el)}
   $('board').append(b)
 })
}
async function run(action='list'){
 const id=++serial, temp=+$('temp').value, p=+$('p').value
 $('tv').value=temp.toFixed(1); $('pv').value=p.toFixed(2)
 $('error').textContent=''; busy=true
 let data={action,temp,p,text:w.value,branch:$('branch').value,start:$('start').value}
 if(seed!==null)data.seed=Number(seed)
 try{
  const response=await fetch('/run',{method:'POST',body:JSON.stringify(data)})
  const d=await response.json()
  if(id!==serial)return
  if(d.error)throw Error(d.error)
  if(d.rows){
    if(d.text)w.value=d.text
    bars(d); out.textContent=d.added?'Added · '+d.added:'Draw one piece or compare three runs from the same box.'
  }
  if(d.group)out.innerHTML='<div class=group>'+d.group.map(s=>'<div><b>'+s.split(' ')[0]+'</b>'+s.slice(s.indexOf(' ')+1)+' …</div>').join('')+'</div>'
  if(d.hits)out.textContent='100 draws · '+Object.entries(d.hits).sort((a,b)=>b[1]-a[1]).map(([k,v])=>k+' '+v).join('  /  ')
  if(d.guess){
    clearHour()
    $('hourResult').textContent=d.branch+' cafe opens at …   Writer · '+d.guess+'   /   Schedule · '+d.truth
    $('confirm').hidden=false
    $('confirm').onclick=()=>{hour=d.truth; $('hourResult').textContent=d.branch+' · confirmed for '+hour+' in the morning'; $('confirm').hidden=true}
  }
  if(d.names)showNames(d)
 }catch(e){
  if(id!==serial)return
  $('error').textContent=e.message; out.textContent=''
  $('rows').hidden=true; $('practice').textContent=''
 }finally{if(id===serial)busy=false}
}
for(let id of ['draw','write','again','hundred','hour','raw','fresh'])$(id).onclick=()=>run(id)
function update(){
 if($('lesson').hidden){++serial; busy=false; $('tv').value=(+$('temp').value).toFixed(1); $('pv').value=(+$('p').value).toFixed(2)}
 else run()
}
for(let el of [w,$('temp'),$('p')])el.oninput=update
$('reset').onclick=()=>{w.value=w.defaultValue; $('temp').value=$('p').value=1; run()}
function tab(job){
 ++serial; busy=false; $('error').textContent=''
 $('lesson').hidden=$('controls').hidden=job; $('jobs').hidden=!job
 $('jobsTab').classList.toggle('active',job); $('lab').classList.toggle('active',!job)
 clearSign()
 if(job)out.textContent='Try an hour, check it, then choose a name. New names skip practice copies and repeats. Read each one aloud.'
 else run()
}
$('lab').onclick=()=>tab(false); $('jobsTab').onclick=()=>tab(true)
$('branch').onchange=()=>{++serial; busy=false; clearHour()}
$('start').oninput=()=>{++serial; busy=false; clearNames()}
$('open').onclick=()=>{
 if(!name||!hour){$('error').textContent='Confirm the schedule and pick a name.';return}
 clearSign(); $('error').textContent=''
 const doc='<!doctype html><meta charset=utf-8><title>Café sign</title><style>body{margin:0;text-align:center;background:#ffcb3d;color:#141b3c;font:36px system-ui;padding:46px 8px;text-transform:capitalize}h1{margin:20px 0;font-size:min(12vw,88px)}</style>'+
 $('branch').value+' · Café<h1>'+name+'</h1>Open from '+hour+' AM'
 url=URL.createObjectURL(new Blob([doc],{type:'text/html'}))
 $('save').href=$('sign').src=url; $('sign').hidden=$('save').hidden=false
}
run()
</script></html>""".replace("OPTIONS", "".join(f"<option>{b}</option>" for b in BRANCHES))


class Handler(BaseHTTPRequestHandler):
    def reply(self, mime, body, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        self.reply("text/html", PAGE)

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 65536:
                raise ValueError("Check the length of the text.")
            data = json.loads(self.rfile.read(size))
            self.reply("application/json", json.dumps(run(data)))
        except (ValueError, TypeError, KeyError, AttributeError) as e:
            self.reply("application/json", json.dumps(dict(error=str(e))), 400)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv)>1 else 8080
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"Open http://localhost:{port}", flush=True)
    server.serve_forever()
