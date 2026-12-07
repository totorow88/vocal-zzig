import subprocess,time,re,json,os,xml.etree.ElementTree as ET
from pathlib import Path
out=Path("native-audio/build");out.mkdir(exist_ok=True)
results=[]
def adb(*args):return subprocess.check_output(["adb",*args],text=True,stderr=subprocess.STDOUT,timeout=45)
def add(name,ok,detail):
  item={"name":name,"pass":bool(ok),"detail":detail};results.append(item);print(json.dumps(item,ensure_ascii=False),flush=True)
def poll(fn,timeout=20):
  deadline=time.monotonic()+timeout
  while time.monotonic()<deadline:
    result=fn()
    if result:return result
    time.sleep(.4)
  raise AssertionError("timeout")
def session():
  s=adb("shell","dumpsys","media_session"); (out/"qa-media.txt").write_text(s)
  i=s.find("ZzigNativeAudio")
  if i<0:return (-1,-1)
  m=re.search(r"state=PlaybackState\s*\{state=(?:[A-Z_]+\()?(\d+)\)?,\s*position=(\d+)",s[i:i+12000])
  return (int(m[1]),int(m[2])) if m else (-1,-1)
def click(text):
  for _ in range(4):
    adb("shell","uiautomator","dump","/sdcard/zzig-ui.xml")
    tree=ET.fromstring(adb("shell","cat","/sdcard/zzig-ui.xml"))
    n=next((n for n in tree.iter("node") if n.attrib.get("text")==text),None)
    if n is not None:
      x,y,x2,y2=map(int,re.findall(r"\d+",n.attrib["bounds"]));adb("shell","input","tap",str((x+x2)//2),str((y+y2)//2));return
    adb("shell","input","swipe","500","1400","500","500","400")
  raise AssertionError("missing UI "+text)
def check(name,fn):
  try:fn()
  except Exception as e:add(name,False,str(e))
try:
  adb("install","-r",str(out/"zzig-audio-test.apk"))
  adb("shell","pm","grant","com.zzig.nativeaudio","android.permission.POST_NOTIFICATIONS")
  adb("shell","input","keyevent","224");adb("shell","wm","dismiss-keyguard")
  launch=adb("shell","am","start","-W","-n","com.zzig.nativeaudio/.MainActivity")
  print("LAUNCH",launch,flush=True)
  assert "Status: ok" in launch,launch
  click("테스트 음원 재생")
  first=poll(lambda: (s if (s:=session())[0]==3 and s[1]>200 else None))
  add("native-playback",True,first)
  def lock():
    adb("shell","input","keyevent","223")
    power=poll(lambda: (p if "mWakefulness=Asleep" in (p:=adb("shell","dumpsys","power")) or "mWakefulness=Dozing" in p or "Display Power: state=OFF" in p else None))
    (out/"qa-power.txt").write_text(power)
    s=session();t=poll(lambda: (v if (v:=session())[0]==3 and v[1]>s[1]+2500 else None),12)
    add("screen-off-position-advances",True,{"before":s,"after":t,"screenOff":True})
  check("screen-off-position-advances",lock)
  def pause():
    adb("shell","cmd","media_session","dispatch","pause")
    s=poll(lambda:(v if (v:=session())[0]==2 else None));time.sleep(1.2);t=session()
    add("system-media-pause",s[0]==t[0]==2 and abs(s[1]-t[1])<250,{"before":s,"after":t})
  check("system-media-pause",pause)
  def resume():
    s=session();adb("shell","cmd","media_session","dispatch","play")
    t=poll(lambda:(v if (v:=session())[0]==3 and v[1]>s[1]+1000 else None),12)
    add("system-media-resume",True,{"before":s,"after":t})
  check("system-media-resume",resume)
  def stop():
    adb("shell","cmd","media_session","dispatch","stop")
    s=poll(lambda:(v if (v:=session())[0]==2 else None));time.sleep(1.2);t=session()
    add("system-media-stop",t[0]==2 and abs(t[1]-s[1])<250,{"before":s,"after":t})
  check("system-media-stop",stop)
  adb("shell","input","keyevent","224");adb("shell","wm","dismiss-keyguard")
  adb("shell","am","start","-W","-n","com.zzig.nativeaudio/.MainActivity")
  def repeat():
    click("A-B 반복 적용")
    poll(lambda:(v if (v:=session())[0]==3 and v[1]<3000 else None))
    prev=session();deadline=time.monotonic()+16;wrapped=False
    while time.monotonic()<deadline:
      cur=session()
      if prev[1]>8000 and cur[1]<3000 and cur[0]==3:wrapped=True;break
      prev=cur;time.sleep(.4)
    add("native-ab-wrap",wrapped,{"last":prev,"current":cur})
  check("native-ab-wrap",repeat)
finally:
  try:
    log=adb("logcat","-d","-t","1500");(out/"qa-logcat.txt").write_text(log)
    print("\n".join(x for x in log.splitlines() if "FATAL EXCEPTION" in x or "AndroidRuntime" in x)[-5000:],flush=True)
  except Exception:pass
  (out/"qa-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
if len(results)!=6 or not all(x["pass"] for x in results):raise SystemExit(1)
