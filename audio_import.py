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

PAGE="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>찍찍이 · 원곡 가져오기</title><style> *{box-sizing:border-box}body{margin:0;background:#111820;color:#e9eef3;font:15px system-ui}main{max-width:520px;margin:auto;padding:18px}h1{font-size:22px}section{padding:16px;border:1px solid #36485a;background:#202a35;border-radius:12px}label{display:block;margin:12px 0 5px}input:not([type=checkbox]),button{width:100%;min-height:44px;padding:10px;color:inherit;background:#111820;border:1px solid #546a80;border-radius:7px;font:inherit}button{margin-top:12px;background:#15647c;cursor:pointer}button:disabled{opacity:.5}small,p{line-height:1.6;color:#abb9c7}audio{width:100%;margin-top:12px}a{color:#9ce4f3}#out{white-space:pre-wrap;overflow-wrap:anywhere} .check{display:flex;gap:9px;align-items:flex-start} .check input{margin-top:5px}</style><main><h1>찍찍이 · 원곡 MP3 가져오기</h1><p>1단계 · 가수와 반주를 분리하기 위한 원본 음원 준비</p><section><label for="url">유튜브 주소</label><input id="url" inputmode="url" placeholder="https://www.youtube.com/watch?v=..."><label for="code">개인 접근 코드</label><input id="code" type="password" autocomplete="current-password"><label class="check"><input id="allowed" type="checkbox"><span>서비스 또는 권리자가 다운로드와 처리를 허용한 영상입니다.</span></label><button id="go">원곡 MP3 가져오기</button><p id="out" role="status">최대 10분 · 원본 25MB</p><audio id="audio" controls hidden></audio><p><a id="save" hidden download="original.mp3">MP3 저장</a></p><small>원곡만 가져옵니다. 가수 음성과 반주 분리는 아직 적용되지 않았습니다.</small></section><p><a href="https://vocal-zzig-mobile.onrender.com">기존 찍찍이 열기</a></p></main><script>const $=id=>document.getElementById(id);let objectUrl;try{$('code').value=sessionStorage.getItem('importCode')||''}catch{}$('go').onclick=async()=>{if(!$('allowed').checked){$('out').textContent='다운로드 허용 여부를 확인하세요.';return}if(!$('url').value.trim()||!$('code').value){$('out').textContent='주소와 접근 코드를 입력하세요.';return}$('go').disabled=true;$('audio').pause();$('audio').hidden=true;$('save').hidden=true;$('out').textContent='원본 음원 요청 중 · 완료 여부를 확인하고 있습니다.';try{sessionStorage.setItem('importCode',$('code').value)}catch{}try{const r=await fetch('/api/import',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:$('url').value,code:$('code').value,allowed:true})});if(!r.ok){let m;try{m=(await r.json()).error}catch{m='서버 응답 오류 '+r.status}throw Error(m)}const b=await r.blob();if(!b.size||!b.type.includes('audio/mpeg'))throw Error('MP3 파일 응답이 아닙니다.');if(objectUrl)URL.revokeObjectURL(objectUrl);objectUrl=URL.createObjectURL(b);$('audio').src=objectUrl;$('audio').hidden=false;$('save').href=objectUrl;$('save').hidden=false;$('out').textContent='MP3 수신 완료 · '+(b.size/1048576).toFixed(2)+' MB. 재생 버튼으로 확인하세요.'}catch(e){$('out').textContent='실패: '+e.message}finally{$('go').disabled=false}};</script></html>"""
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
