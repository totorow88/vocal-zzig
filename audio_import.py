import os, sys, re, json, tempfile, subprocess, hmac, threading, time
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import imageio_ffmpeg

FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
LOCK=threading.Lock()
LAST=0
ID=re.compile(r"^[A-Za-z0-9_-]{11}$")
def video_id(value):
    if not isinstance(value,str) or len(value)>2048: raise ValueError("올바른 유튜브 주소를 입력하세요.")
    value=value.strip()
    if ID.fullmatch(value): return value
    u=urlsplit(value)
    if u.scheme!="https" or u.username or u.password or u.port not in (None,443): raise ValueError("HTTPS 유튜브 주소만 가능합니다.")
    if u.hostname=="youtu.be": v=u.path.strip("/")
    elif u.hostname in ("youtube.com","www.youtube.com","m.youtube.com","music.youtube.com"):
        v=parse_qs(u.query).get("v",[""])[0] if u.path=="/watch" else (u.path.split("/")[2] if re.fullmatch(r"/(?:shorts|live|embed)/[^/]+/?",u.path) else "")
    else: v=""
    if not ID.fullmatch(v): raise ValueError("올바른 단일 영상 주소를 입력하세요.")
    return v

def run(args,timeout):
    return subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
def convert(src,dst):
    result=run([FFMPEG,"-nostdin","-v","error","-y","-i",str(src),"-vn","-map","0:a:0","-t","600","-ac","2","-ar","44100","-codec:a","libmp3lame","-b:a","192k",str(dst)],40)
    if result.returncode or not dst.is_file() or dst.stat().st_size<1024: raise RuntimeError("MP3 변환에 실패했습니다.")
def extract(v,folder):
    path=Path(folder)
    result=run([sys.executable,"-m","yt_dlp","--ignore-config","--no-cache-dir","--no-playlist","--socket-timeout","12","--retries","0","--fragment-retries","0","--no-progress","--no-part","--max-filesize","25M","--match-filter","duration <= 600 & !is_live","-f","bestaudio/best","-o",str(path/"source.%(ext)s"),"--","https://www.youtube.com/watch?v="+v],75)
    candidates=[p for p in path.glob("source.*") if p.is_file() and p.stat().st_size>0 and p.stat().st_size<=25*1024*1024]
    if result.returncode or len(candidates)!=1:
        err=result.stderr.decode("utf-8","replace").lower()
        if any(x in err for x in ("403","sign in","bot","429","authentication","not available","private","restricted")): raise RuntimeError("YouTube 접근 제한으로 다운로드하지 못했습니다. 허용된 원본 음원을 이용하세요.")
        raise RuntimeError("음원 가져오기 실패: 영상 제한·10분/25MB 한도·네트워크 상태를 확인하세요.")
    dst=path/"original.mp3"
    convert(candidates[0],dst)
    return dst

PAGE=r"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>찍찍이 · 자동 보컬 분리</title><style>
*{box-sizing:border-box}body{margin:0;background:#111820;color:#e9eef3;font:14px system-ui}main{max-width:560px;margin:auto;padding:14px}h1{font-size:21px;margin:4px 0 10px}h2{font-size:15px;margin:0 0 10px}section{background:#202b36;border:1px solid #435466;border-radius:10px;padding:12px;margin:10px 0}label{display:block;margin:8px 0 4px}input:not([type=checkbox]):not([type=range]),button{font:inherit;color:inherit;background:#141e28;border:1px solid #52677b;border-radius:6px;padding:10px;min-width:0}input[type=url],input[type=password]{width:100%}button{min-height:42px;cursor:pointer}button.primary{width:100%;background:#176b85;margin-top:8px}button:disabled{opacity:.45}button.on{background:#176b85}input[type=range]{width:100%;accent-color:#72cee5;min-width:0;min-height:34px}small,p{line-height:1.6;color:#acbbc9;margin:8px 0}a{color:#92dbee}#status{white-space:pre-wrap;overflow-wrap:anywhere}#status.error{color:#ffb8a8}.check{display:flex;gap:8px;align-items:flex-start}.check input{margin-top:4px}.row{display:flex;align-items:center;gap:6px;flex-wrap:wrap}.row button{flex:1;white-space:nowrap}.mix{display:grid;grid-template-columns:80px minmax(0,1fr) 42px;gap:7px;align-items:center}.mix output{text-align:right;font-variant-numeric:tabular-nums}.clock{font:17px monospace;color:#9be1f0}.hidden,[hidden]{display:none!important}details{margin-top:8px}#progress{width:100%}.note{font-size:12px}.statusbox{min-height:50px}#local{max-width:100%}.seekline{margin:8px 0}.mix label{margin:0}
</style></head><body><main><h1>찍찍이 · 자동 보컬 분리</h1><p>원곡 URL → MP3 → AI 보컬·반주 분리 → 두 음량 조절</p><section><label for="url">유튜브 주소</label><input id="url" type="url" inputmode="url" placeholder="유튜브 주소 붙여넣기"><details id="auth"><summary>최초 1회 접근 설정</summary><label for="code">개인 접근 코드</label><input id="code" type="password" autocomplete="current-password"><label class="check"><input id="allowed" type="checkbox"><span>다운로드 및 음원 처리가 허용된 영상만 이용합니다.</span></label></details><button class="primary" id="go">자동 가져오기 · 분리</button><p class="note">일반·Shorts·공유 링크 지원. 비공개, 접근 제한, 10분 초과 영상은 지원하지 않습니다.</p><details><summary>유튜브 가져오기 실패 시: 원본 파일 선택</summary><input type="file" id="local" accept="audio/*,video/mp4"><button id="localGo">선택한 파일 자동 분리</button></details><div class="statusbox"><p id="status" role="status">영상 주소를 입력하세요.</p><progress id="progress" hidden></progress></div><a id="save" hidden download="original.mp3">가져온 MP3 저장</a></section>
<section id="mixer" hidden><h2>가수 · 반주 믹서</h2><div class="mix"><label for="voice">가수 목소리</label><input id="voice" type="range" min="0" max="100" value="100"><output id="voiceVal">100%</output><label for="inst">반주</label><input id="inst" type="range" min="0" max="100" value="100"><output id="instVal">100%</output></div><div class="row"><button id="voiceOnly">가수만</button><button id="instOnly">반주만</button><button id="both">둘 다</button></div><div class="seekline"><div class="row"><span class="clock" id="clock">00:00 / 00:00</span><span id="range"></span></div><input id="seek" type="range" min="0" max="1" step="0.01" value="0" aria-label="재생 위치"></div><div class="row"><button id="play">재생</button><button id="stop">정지</button></div><div class="row"><button id="start">현재 시작점</button><button id="end">현재 끝점</button><button id="loop">반복</button><button id="clear">해제</button></div><details><summary>분리 파일 저장 / 트랙 확인</summary><p><a id="vsave" download="vocals.wav">보컬 WAV</a> · <a id="isave" download="instrumental.wav">반주 WAV</a></p><button id="swap">가수·반주 트랙 바꾸기</button><p class="note">모델 출력 순서 확인용. 음원 분리는 AI 추정으로 일부 잔음이 남을 수 있습니다.</p></details></section><p><a href="https://vocal-zzig-mobile.onrender.com">기존 찍찍이 열기</a></p></main><script>
'use strict';
const $=id=>document.getElementById(id);
let ctx,separator,buffers=[],urls=[],original=null,gains=[],nodes=[],duration=0,offset=0,started=0,running=false,loop=false,a=null,b=null,busy=false;
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v));
const say=(msg,error=false)=>{$('status').textContent=msg;$('status').classList.toggle('error',error)};
function configSave(){try{sessionStorage.setItem('importCode',$('code').value);localStorage.setItem('allowedAudioImport',String($('allowed').checked))}catch{}}
try{$('code').value=sessionStorage.getItem('importCode')||'';$('allowed').checked=localStorage.getItem('allowedAudioImport')==='true'}catch{}
$('auth').open=!$('code').value||!$('allowed').checked;
$('code').onchange=configSave;$('allowed').onchange=configSave;
function audioContext(){if(!ctx){ctx=new (window.AudioContext||window.webkitAudioContext)();gains=[ctx.createGain(),ctx.createGain()];const compressor=ctx.createDynamicsCompressor();compressor.threshold.value=-3;compressor.ratio.value=12;gains.forEach(g=>g.connect(compressor));compressor.connect(ctx.destination);volumes()}return ctx}
function volumes(){['voice','inst'].forEach((id,i)=>{let v=Number($(id).value);$(id+'Val').textContent=v+'%';if(gains[i])gains[i].gain.setTargetAtTime(v/100,ctx.currentTime,.01)})}
function preset(v,i){$('voice').value=v;$('inst').value=i;volumes()}
$('voice').oninput=volumes;$('inst').oninput=volumes;$('voiceOnly').onclick=()=>preset(100,0);$('instOnly').onclick=()=>preset(0,100);$('both').onclick=()=>preset(100,100);
function at(){return running?clamp(offset+ctx.currentTime-started,0,duration):offset}
function halt(){running=false;for(const n of nodes){try{n.stop()}catch{}try{n.disconnect()}catch{}}nodes=[];$('play').textContent='재생'}
function pause(){let p=at();halt();offset=p;paint()}
function startAt(p){if(buffers.length!==2)return;halt();offset=clamp(p,0,duration);if(offset>=duration-.01)offset=loop&&a!==null&&b!==null?a:0;started=ctx.currentTime+.04;nodes=buffers.map((buffer,i)=>{let n=ctx.createBufferSource();n.buffer=buffer;n.connect(gains[i]);n.start(started,offset);return n});running=true;$('play').textContent='일시정지';paint()}
async function playToggle(){if(running){pause();return}try{await audioContext().resume();startAt(loop&&a!==null&&b!==null&&(offset<a||offset>=b)?a:offset)}catch(e){say('재생 실패: '+e.message,true)}}
$('play').onclick=playToggle;$('stop').onclick=()=>{halt();offset=loop&&a!==null?a:0;paint()};
$('seek').oninput=()=>{const p=Number($('seek').value);if(running)startAt(p);else{offset=p;paint()}};
$('start').onclick=()=>{a=at();if(b!==null&&b<=a){b=null;loop=false}paint()};
$('end').onclick=()=>{if(a===null){say('시작점을 먼저 선택하세요.',true);return}let p=at();if(p<=a+.1){say('끝점은 시작점보다 뒤여야 합니다.',true);return}b=p;loop=true;paint()};
$('loop').onclick=()=>{if(a===null||b===null){say('시작점과 끝점을 지정하세요.',true);return}loop=!loop;paint()};
$('clear').onclick=()=>{a=b=null;loop=false;paint()};
function fmt(s){let n=Math.floor(Math.max(0,s));return String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0')}
function paint(){let p=at();$('clock').textContent=fmt(p)+' / '+fmt(duration);$('seek').value=p;$('range').textContent=a===null?'':fmt(a)+' – '+(b===null?'…':fmt(b));$('loop').classList.toggle('on',loop)}
setInterval(()=>{if(!running)return;let p=at();if(loop&&a!==null&&b!==null&&p>=b)startAt(a);else if(p>=duration-.01){halt();offset=duration;paint()}else paint()},50);
function cleanup(){halt();buffers=[];duration=offset=0;a=b=null;loop=false;urls.forEach(x=>URL.revokeObjectURL(x));urls=[];if(original)URL.revokeObjectURL(original);original=null;$('save').hidden=true;$('mixer').hidden=true}
async function split(blob){original=URL.createObjectURL(blob);if(blob.type==='audio/mpeg'){$('save').href=original;$('save').hidden=false}say('2/3 · AI 모델 준비 중. 처음에는 모델을 내려받습니다.');if(!separator){const lib=await import('https://esm.sh/web-audio-separation@0.3.1?bundle&deps=onnxruntime-web@1.29.0');if(typeof lib.createSeparator!=='function')throw Error('AI 분리 라이브러리 불러오기 실패');const model=lib.createSeparator('UVR-MDX-NET-Voc_FT',{mdx:{batchSize:1,executionProviders:['webgpu','wasm']}});await model.loadModel();separator=model}say('3/3 · 가수와 반주 분리 중. 이 화면을 유지하세요.');let out=await separator.separate(original);if(!Array.isArray(out)||out.length!==2||out[0]===out[1])throw Error('두 개의 분리 음원이 생성되지 않았습니다.');urls=out;const ac=audioContext();const decoded=await Promise.all(urls.map(async u=>{const r=await fetch(u);if(!r.ok)throw Error('분리 음원 읽기 실패');return ac.decodeAudioData(await r.arrayBuffer())}));if(decoded.some(x=>!x.length||!Number.isFinite(x.duration))||Math.abs(decoded[0].duration-decoded[1].duration)>.25)throw Error('분리 음원 길이가 맞지 않습니다.');buffers=decoded;duration=Math.min(...decoded.map(x=>x.duration));$('seek').max=duration;$('vsave').href=urls[0];$('isave').href=urls[1];$('mixer').hidden=false;preset(100,100);paint();say('분리된 두 음원 준비 완료 · 재생을 눌러 가수와 반주를 조절하세요.')}
$('swap').onclick=()=>{if(buffers.length!==2)return;let p=at(),was=running;halt();buffers.reverse();urls.reverse();$('vsave').href=urls[0];$('isave').href=urls[1];offset=p;if(was)startAt(p);else paint()};
async function work(getBlob){if(busy)return;busy=true;cleanup();$('go').disabled=$('localGo').disabled=true;$('progress').hidden=false;try{const ac=audioContext();await ac.resume();const blob=await getBlob();if(!blob.size)throw Error('원본 음원이 비어 있습니다.');await split(blob)}catch(e){say('실패: '+(e.message||String(e)),true)}finally{busy=false;$('go').disabled=$('localGo').disabled=false;$('progress').hidden=true}}
$('go').onclick=()=>{if(!$('url').value.trim()){say('유튜브 주소를 입력하세요.',true);return}if(!$('code').value||!$('allowed').checked){$('auth').open=true;say('최초 1회 접근 설정을 완료하세요.',true);return}configSave();work(async()=>{say('1/3 · 원곡 MP3 가져오는 중');const r=await fetch('/api/import',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:$('url').value,code:$('code').value,allowed:true})});if(!r.ok){let msg;try{msg=(await r.json()).error}catch{msg='서버 응답 '+r.status}throw Error(msg)}const blob=await r.blob();if(!blob.type.includes('audio/mpeg'))throw Error('MP3 응답이 아닙니다.');return blob})};
$('localGo').onclick=()=>{const f=$('local').files[0];if(!f){say('파일을 먼저 선택하세요.',true);return}if(f.size>25*1024*1024){say('파일 크기는 25MB 이하로 선택하세요.',true);return}work(async()=>f)};
</script></body></html>"""
class Handler(BaseHTTPRequestHandler):
    def reply(self,code,body,mime):
        self.send_response(code);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(body)
    def error(self,code,msg): self.reply(code,json.dumps({"error":msg},ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        if self.path=="/health": self.reply(200,b'{"ok":true}',"application/json")
        elif self.path.split("?")[0]=="/": self.reply(200,PAGE.encode(),"text/html; charset=utf-8")
        else: self.error(404,"페이지 없음")
    def do_POST(self):
        global LAST
        if self.path!="/api/import": return self.error(404,"페이지 없음")
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=8192: return self.error(400,"요청 크기 오류")
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict): raise ValueError("요청 오류")
            code=os.environ.get("IMPORT_CODE","")
            if not code or not isinstance(data.get("code"),str) or not hmac.compare_digest(code,data["code"]): return self.error(403,"접근 코드가 일치하지 않습니다.")
            if data.get("allowed") is not True: return self.error(400,"다운로드 허용 여부를 확인하세요.")
            v=video_id(data.get("url"))
        except (ValueError,TypeError): return self.error(400,"올바른 영상 주소를 입력하세요.")
        if not LOCK.acquire(blocking=False): return self.error(429,"다른 음원 처리 중입니다.")
        try:
            if time.monotonic()-LAST<10: return self.error(429,"요청 간격 제한입니다.")
            LAST=time.monotonic()
            with tempfile.TemporaryDirectory() as folder:
                dst=extract(v,folder)
                body=dst.read_bytes()
                if len(body)>16*1024*1024: return self.error(422,"변환 파일 크기 초과")
                self.reply(200,body,"audio/mpeg")
        except subprocess.TimeoutExpired: self.error(504,"음원 처리 시간이 초과되었습니다.")
        except RuntimeError as e: self.error(422,str(e))
        except (BrokenPipeError,ConnectionResetError): pass
        except Exception: self.error(500,"음원 처리 서버 오류")
        finally: LOCK.release()

def self_test():
    assert video_id("https://youtu.be/HYouXdG57Mc")=="HYouXdG57Mc"
    assert video_id("https://www.youtube.com/watch?v=HYouXdG57Mc")=="HYouXdG57Mc"
    for bad in ("https://evil.example/watch?v=HYouXdG57Mc","https://youtube.com.evil.example/watch?v=HYouXdG57Mc","http://youtube.com/watch?v=HYouXdG57Mc","https://user@youtube.com/watch?v=HYouXdG57Mc"):
        try: video_id(bad)
        except ValueError: continue
        raise AssertionError("invalid URL accepted")
    with tempfile.TemporaryDirectory() as d:
        a=Path(d)/"test.wav"; b=Path(d)/"test.mp3"
        p=run([FFMPEG,"-nostdin","-v","error","-f","lavfi","-i","sine=frequency=440:duration=1","-y",str(a)],15)
        assert p.returncode==0
        convert(a,b)
        p=run([FFMPEG,"-nostdin","-v","error","-i",str(b),"-f","null","-"],15)
        assert p.returncode==0
        assert b.stat().st_size>1024
    assert run([sys.executable,"-m","yt_dlp","--version"],15).returncode==0
    print("SELF_TEST_PASS: URL validation, actual WAV to MP3 encoding and decoding, yt-dlp import")
if __name__=="__main__":
    if "--self-test" in sys.argv: self_test()
    else: ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler).serve_forever()
