function patchBackground(html){
 const re=/<script id="studio-data" type="application\/json">([\s\S]*?)<\/script>/;
 const data=html.match(re)[1];
 const start="(function(){\n const host=document.getElementById('v715Recorder');if(!host)return;\n const box=document.createElement('details');box.id='bg718Box';";
 const end="\n\n(function(){\n const host=document.getElementById('v715Recorder');\n if(!host)return;\n const box=document.createElement('details');box.id='morphe719';";
 if(html.split(start).length!==2||html.split(end).length!==2)throw Error('UNEXPECTED original background block');
 const a=html.indexOf(start),b=html.indexOf(end,a);
 const old=html.slice(a,b),sliceStart=old.indexOf(' async function sliceToWav('),sliceEnd=old.indexOf('\n playButton.onclick=',sliceStart);
 if(sliceStart<0||sliceEnd<0)throw Error('UNEXPECTED WAV decoder');
 const decoder=old.slice(sliceStart,sliceEnd);
 const block=[
 "(function(){",
 " const host=document.querySelector('header.topbar');if(!host)throw Error('background host missing');",
 " const box=document.createElement('details');box.id='bg718Box';box.open=true;",
 " box.style.cssText='margin:10px auto;padding:12px;max-width:1050px;border:1px solid #315770;border-radius:12px;background:#112437';",
 " box.innerHTML='<summary style=\"font-size:15px;font-weight:700\">화면 꺼짐 재생 · 내 음원</summary><p>사용 권한이 있는 MP3/M4A/WAV를 선택하세요. 유튜브 영상의 화면 꺼짐 재생은 지원하지 않습니다. 구간 반복은 현재 선택 시간의 음원에 적용됩니다.</p><div class=\"bg718Buttons\" style=\"display:flex;flex-wrap:wrap;gap:6px\"><button id=\"bg718Pick\" type=\"button\">파일 선택</button><button id=\"bg718Full\" type=\"button\">▶ 전체곡</button><button id=\"bg718Play\" type=\"button\">↻ 선택 구간 반복</button><button id=\"bg718Pause\" type=\"button\">Ⅱ 일시정지</button><button id=\"bg718Stop\" type=\"button\">■ 정지</button></div><input id=\"bg718Input\" type=\"file\" accept=\"audio/*,.mp3,.m4a,.wav\" hidden><audio id=\"bg718Audio\" preload=\"metadata\" controls></audio><p id=\"bg718Status\" role=\"status\" aria-live=\"polite\">기기에 있는 음원을 선택하세요. 파일은 서버에 업로드되지 않습니다.</p>';",
 " host.after(box);",
 " const el=id=>document.getElementById(id),audio=el('bg718Audio'),status=el('bg718Status');",
 " const msg=t=>status.textContent=t;let chosen=null,url=null,key='',active=false,seq=0,mode='full';",
 " const sourceFile=()=>chosen;",
 " const clipRange=()=>{const line=S.activeLyricLine?.song===S.songKey?S.activeLyricLine:null;const r=line?[Number(line.start),Number(line.end)]:curRange();if(!(r[0]>=0&&r[1]>r[0]+.2&&r[1]-r[0]<=120))throw Error('0.3초~2분 범위의 소절을 선택하세요.');return r;};",
 " const display=t=>Math.max(0,t).toFixed(1)+'초';",
 " const actions=['play','pause','stop'];",
 " const isRecording=()=>S.recording||S.recordPreparing;",
 " function media(state){const ms=navigator.mediaSession;if(!ms||!active)return;try{if(typeof MediaMetadata!=='undefined')ms.metadata=new MediaMetadata({title:(chosen?.name||'내 음원'),artist:'보컬 찍찍이',album:mode==='clip'?'선택 구간 반복':'화면 꺼짐 재생'});ms.playbackState=state;}catch{}",
 "  const handlers={play:()=>{if(active&&!isRecording())audio.play().catch(e=>msg('재생 실패: '+e.message));},pause:()=>{if(active)audio.pause();},stop:()=>{if(active){audio.pause();msg('정지 · 현재 위치 유지');}}};",
 "  for(const name of actions)try{ms.setActionHandler(name,handlers[name]);}catch{}",
 " }",
 " function deactivate(){seq++;if(!active&&audio.paused)return;active=false;audio.pause();try{const ms=navigator.mediaSession;if(ms){ms.playbackState='none';for(const name of actions)try{ms.setActionHandler(name,null)}catch{}}}catch{};msg('다른 재생으로 전환 · 내 음원 일시정지');}",
 " window.zzBackgroundDeactivate=deactivate;window.zzBackgroundActive=()=>active;",
 " function release(){audio.pause();audio.removeAttribute('src');audio.load();if(url)URL.revokeObjectURL(url);url=null;key='';}",
 " function stopOthers(){S.pending=null;try{window.zzStopAllPractice?.()}catch{};try{pausePlayback()}catch{};try{S.yt?.pauseVideo?.()}catch{};S.segment=false;for(const a of document.querySelectorAll('audio,video'))if(a!==audio)try{a.pause()}catch{};}",
 " audio.addEventListener('play',()=>{if(isRecording()){audio.pause();msg('녹음 중에는 재생할 수 없습니다.');return;}active=true;stopOthers();});",
 " audio.addEventListener('playing',()=>{if(!active)return;media('playing');msg((mode==='clip'?'선택 구간 반복':'전체곡')+' 재생 중 · 잠금 화면에서 미디어 제어를 확인하세요.');});",
 " audio.addEventListener('pause',()=>{if(active){media('paused');msg('일시정지 · 현재 위치 유지');}});",
 " audio.addEventListener('ended',()=>{if(active){media('paused');msg('전체곡 재생 완료');}});",
 " audio.addEventListener('error',()=>{if(active){media('paused');msg('음원을 재생할 수 없습니다. 지원 형식을 확인하세요.');}});",
 " document.addEventListener('play',e=>{if(e.target!==audio&&e.target instanceof HTMLMediaElement&&active)deactivate();},true);",
 " el('bg718Pick').onclick=()=>el('bg718Input').click();",
 " el('bg718Input').onchange=e=>{const f=e.target.files?.[0];if(!f)return;deactivate();release();chosen=f;msg('선택: '+f.name+' · 전체곡 또는 구간 반복을 누르세요.');};",
 " el('bg718Pause').onclick=()=>{if(!audio.src)return msg('먼저 음원을 재생하세요.');if(audio.paused&&!isRecording())audio.play().catch(e=>msg('재생 실패: '+e.message));else audio.pause();};",
 " el('bg718Stop').onclick=()=>{audio.pause();msg('정지 · 현재 위치 유지');};",
 decoder,
 " async function begin(kind){const f=sourceFile();if(!f){msg('사용 권한이 있는 음원을 먼저 선택하세요.');el('bg718Input').click();return;}if(isRecording())return msg('녹음을 종료한 후 사용하세요.');",
 "  const token=++seq;let range=null;try{if(kind==='clip')range=clipRange();}catch(e){return msg(e.message);}",
 "  const nextKey=[f.name,f.size,f.lastModified,kind,...(range||[])].join('|');",
 "  if(key!==nextKey||!url){msg(kind==='clip'?'반복 구간 준비 중…':'음원 준비 중…');let blob;",
 "   try{blob=kind==='clip'?await sliceToWav(f,...range):f;}catch(e){if(seq===token)msg('준비 실패: '+e.message);return;}",
 "   if(seq!==token||chosen!==f||isRecording())return;active=false;release();url=URL.createObjectURL(blob);key=nextKey;audio.src=url;audio.load();",
 "  }",
 "  if(seq!==token||isRecording())return;mode=kind;audio.loop=kind==='clip';active=true;stopOthers();try{await audio.play();}catch(e){media('paused');msg('음원 준비 완료 · 오디오 ▶ 버튼을 누르세요.');}",
 " }",
 " el('bg718Full').onclick=()=>begin('full');el('bg718Play').onclick=()=>begin('clip');",
 "})();"
 ].join('\n');
 html=html.slice(0,a)+block+html.slice(b);
 const edits=[
 ["function playAt(start,segment){if(!waitSource","function playAt(start,segment){window.zzBackgroundDeactivate?.();if(!waitSource"],
 ["async function startRecording(){\n if(S.recording||S.recordPreparing)return;","async function startRecording(){\n if(S.recording||S.recordPreparing)return;window.zzBackgroundDeactivate?.();"],
 ["const ms=navigator.mediaSession;if(!ms||S.recording||S.recordPreparing||S.mrActiveVideo)return;","const ms=navigator.mediaSession;if(!ms||window.zzBackgroundActive?.()||S.recording||S.recordPreparing||S.mrActiveVideo)return;"],
 ["try{if(navigator.mediaSession)navigator.mediaSession.playbackState='none'}catch{};","try{if(navigator.mediaSession&&!window.zzBackgroundActive?.())navigator.mediaSession.playbackState='none'}catch{};"]
 ];
 for(const [from,to] of edits){if(html.split(from).length!==2)throw Error('UNEXPECTED '+from);html=html.replace(from,()=>to);}
 // Preserve local playback if a late YouTube PLAYING callback arrives.
 const from="if(e.data===YT.PlayerState.PLAYING){if(S.recording||S.recordPreparing){";
 if(html.split(from).length!==2)throw Error('UNEXPECTED player callback');
 html=html.replace(from,()=> "if(e.data===YT.PlayerState.PLAYING){if(window.zzBackgroundActive?.()){try{S.yt?.pauseVideo?.()}catch{}S.playing=false;return;}if(S.recording||S.recordPreparing){");
 if(html.match(re)[1]!==data)throw Error('analysis changed');
 let scripts=0;for(const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)){if(/application\/json|src=/.test(m[1]))continue;new Function(m[2]);scripts++}
 return {html,scripts,patches:edits.length+2};
}
