"""python page.py   ->  open http://localhost:8080 , type two words, watch the picture come out of the noise.
Or press Draw, make a rough sketch with the mouse, and let it be painted. Or press Keep, and change only a word."""
import base64, json, os, sys, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from model import paint
import torch
from paint import load, noise, numbers
from pictures import save_png

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
squeezer, guesser, vocabulary, dev = load()

HTML = """<!doctype html><meta charset=utf-8><title>Tiny Stable Diffusion</title><style>
*{box-sizing:border-box}body{margin:0;background:#141b3c;color:#f7f8ff;font:28px/1.35 Inter,system-ui,sans-serif;display:grid;grid-template-columns:500px 840px 1fr;gap:52px;padding:44px 56px;min-height:100vh}
h1{font-size:42px;line-height:1.15;margin:0 0 34px}label{display:block;margin:0 0 34px;color:#a9b3dc}label b{color:#f7f8ff;float:right;font-size:38px;line-height:1}
input[type=text]{display:block;width:100%;margin-top:10px;padding:18px 20px;font:600 40px Inter,system-ui;background:#1e2752;color:#fff;border:3px solid #3a467f;border-radius:12px;outline:none}input[type=text]:focus{border-color:#ffcb3d}
input[type=range]{display:block;width:100%;margin-top:18px;accent-color:#ffcb3d;height:26px}
button{width:100%;padding:22px;font:700 38px Inter,system-ui;background:#ffcb3d;color:#141b3c;border:0;border-radius:12px;cursor:pointer}button:active{transform:translateY(3px)}
#big{width:840px;height:840px;border-radius:14px;background:#1e2752;display:block}#draw{width:840px;height:840px;border-radius:14px;display:none;cursor:crosshair;touch-action:none}.pick{display:flex;gap:10px;margin:0 0 30px}.pick button{padding:14px 0;font-size:28px;background:#1e2752;color:#a9b3dc;border:3px solid #3a467f}.pick button.on{color:#fff;border-color:#ffcb3d}#how{display:none}.own #how{display:block}label{margin-bottom:26px!important}#say{height:48px;margin:18px 0 0;font-size:36px;white-space:nowrap}#row{display:flex;flex-direction:column;gap:20px}
figure{margin:0;font-size:26px;color:#a9b3dc;line-height:1.25}figure img{width:236px;height:236px;border-radius:10px;display:block;margin-bottom:6px}figure b{color:#f7f8ff}
@media(max-width:1700px){body{grid-template-columns:minmax(280px,1fr) minmax(300px,1.4fr) 180px;gap:28px;padding:28px}#big,#draw{width:100%;height:auto;aspect-ratio:1}figure img{width:180px;height:180px}#say{white-space:normal}}
</style><form id=f><h1>Tiny Stable Diffusion</h1>
<label>What should it paint?<input type=text id=words value="blue cube" autocomplete=off spellcheck=false></label>
<label>Rounds <b id=vs>30</b><input type=range id=steps min=1 max=50 value=30></label>
<label>Guidance <b id=vg>2</b><input type=range id=guidance min=0 max=15 step=0.5 value=2></label>
<label>Seed <b id=vd>1</b><input type=range id=seed min=1 max=40 value=1></label>
<div class=pick><button type=button id=fresh class=on>Noise</button><button type=button id=sketch>Draw</button><button type=button id=keep>Keep</button></div>
<label id=how>Change <b><span id=vc>75</span>%</b><input type=range id=change min=10 max=100 step=5 value=75></label>
<button id=go>Paint</button></form><main><img id=big alt="" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"><canvas id=draw width=840 height=840></canvas><div id=say></div></main><div id=row></div><script>
const $=i=>document.getElementById(i);for(const[a,b]of[["steps","vs"],["guidance","vg"],["seed","vd"],["change","vc"]])$(a).oninput=()=>$(b).textContent=$(a).value;
const C={red:"#d8261f",green:"#1f9a3a",blue:"#2b4fe0",yellow:"#f2c01c",purple:"#8224b0",white:"#f0f0f0"},p=$("draw").getContext("2d");let start=null,shown=null,pen=null;
const mode=m=>{for(const i of["fresh","sketch","keep"])$(i).className=i==m?"on":"";$("f").className=m=="fresh"?"":"own";$("draw").style.display=m=="sketch"?"block":"none";$("big").style.display=m=="sketch"?"none":"block";start=m};
$("fresh").onclick=()=>mode("fresh");$("keep").onclick=()=>{if($("row").firstChild){shown=$("big").src;mode("keep")}};
$("sketch").onclick=()=>{p.fillStyle="#9ea9bd";p.fillRect(0,0,840,840);p.fillStyle="#bdc7db";p.fillRect(0,370,840,470);mode("sketch");$("say").textContent="Draw it roughly"};
const spot=e=>{const r=$("draw").getBoundingClientRect();return[(e.clientX-r.x)*840/r.width,(e.clientY-r.y)*840/r.height]};
$("draw").onpointerdown=e=>{pen=spot(e);line(e)};onpointerup=()=>pen=null;$("draw").onpointermove=e=>pen&&line(e);
function line(e){const[x,y]=spot(e);p.strokeStyle=C[$("words").value.split(" ").find(w=>C[w])]||"#555";p.lineWidth=64;p.lineCap="round";p.beginPath();p.moveTo(...pen);p.lineTo(x,y);p.stroke();pen=[x,y]}
async function dots(){if(!start||start=="fresh")return"";const c=document.createElement("canvas");c.width=c.height=64;const x=c.getContext("2d");x.imageSmoothingQuality="high";let from=$("draw");if(start=="keep"){from=new Image;from.src=shown;await from.decode()}x.drawImage(from,0,0,64,64);const d=x.getImageData(0,0,64,64).data;let o="";for(let i=0;i<d.length;i+=4)o+=String.fromCharCode(d[i],d[i+1],d[i+2]);return btoa(o)}
let busy=false;$("f").onsubmit=async e=>{e.preventDefault();if(busy)return;busy=true;const w=$("words").value,q=new URLSearchParams({words:w,steps:$("steps").value,guidance:$("guidance").value,seed:$("seed").value});
$("say").textContent="Guessing the noise …";const own=await dots();if(own)q.set("change",$("change").value);const r=await(await fetch("/paint?"+q,{method:"POST",body:own})).json();if(start=="sketch"){const f=document.createElement("figure"),k=new Image;k.src=$("draw").toDataURL();f.append(k,"your drawing");$("row").append(f);$("draw").style.display="none";$("big").style.display="block"}
for(let i=0;i<r.frames.length;i++){$("big").src=r.frames[i];$("say").textContent="Round "+(i+1)+" of "+r.frames.length;await new Promise(d=>setTimeout(d,Math.max(60,Math.min(400,2600/r.frames.length))))}
$("say").textContent=r.unknown.length?"It never learned: "+r.unknown.join(", "):"“"+w+"”, seed "+q.get("seed");
const f=document.createElement("figure");f.innerHTML="<img><b></b><br><span></span>";f.firstChild.src=r.frames.at(-1);f.children[1].textContent=w;f.lastChild.textContent=own?"change "+q.get("change")+"%":q.get("steps")+" rounds, guidance "+q.get("guidance");$("row").append(f);while($("row").children.length>3)$("row").firstChild.remove();busy=false};
</script>"""


def picture(pic):
    path = os.path.join(tempfile.gettempdir(), f"tiny_sd_{os.getpid()}.png"); save_png(path, pic, zoom=1)
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


class Page(BaseHTTPRequestHandler):
    def do_POST(self):
        self.do_GET(self.rfile.read(min(20000, int(self.headers.get("Content-Length", 0)))))

    def do_GET(self, own=b""):
        q = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
        if self.path.startswith("/paint"):
            ids, unknown = numbers(q.get("words", ""), vocabulary); frames = []
            steps, guidance, seed = min(50, max(1, int(q.get("steps", 30)))), min(20.0, max(0.0, float(q.get("guidance", 2)))), int(q.get("seed", 1))
            start = None
            if own:         # 64 x 64 dots, 3 colours each: the picture to begin with
                with torch.no_grad():
                    start = squeezer.squeeze((torch.frombuffer(bytearray(base64.b64decode(own)), dtype=torch.uint8).reshape(1, 64, 64, 3).permute(0, 3, 1, 2).float() / 255).to(dev))
            change = min(1.0, max(0.02, float(q.get("change", 100)) / 100))
            paint(guesser, torch.tensor([ids], device=dev), noise(seed).to(dev), steps, guidance, start=start, change=change, watch=lambda i, code, clean: frames.append(picture(squeezer.open(code)[0])))
            body, kind = json.dumps({"frames": frames, "unknown": unknown}).encode(), "application/json"
        else:
            body, kind = HTML.encode(), "text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *a):
        pass


print(f"Open http://localhost:{PORT}  (stop with Ctrl+C)", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), Page).serve_forever()
