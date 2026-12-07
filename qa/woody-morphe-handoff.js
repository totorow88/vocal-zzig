function patchMorphe(html){
 const re=/<script id="studio-data" type="application\/json">([\s\S]*?)<\/script>/;
 const data=html.match(re)[1];
 const start="(function(){\n const host=document.getElementById('v715Recorder');\n if(!host)return;\n const box=document.createElement('details');box.id='morphe719';";
 const end="\n\n})();\n</script>\n<script id=\"v79-layout-script\">";
 if(html.split(start).length!==2||html.split(end).length!==2)throw Error('UNEXPECTED block');
 const a=html.indexOf(start),b=html.indexOf(end,a);if(b<a)throw Error('UNEXPECTED boundaries');
 const block=[
 "(function(){",
 " const host=document.querySelector('header.topbar');if(!host)throw Error('mobile handoff host missing');",
 " const box=document.createElement('section');box.id='morphe719';box.className='morphe719';box.style.cssText='margin:10px auto;padding:12px;max-width:1050px;border:1px solid #43758b;border-radius:12px;background:#112437';",
 " box.innerHTML='<strong>모르페 앱에서 듣기</strong><div class=\"morphe719actions\" style=\"display:flex;flex-wrap:wrap;gap:6px\"><a id=\"morphe719Full\" href=\"#\">▶ 전체곡 열기</a><a id=\"morphe719Link\" href=\"#\">▶ 선택 구간부터 열기</a><a id=\"morphe719Web\" href=\"#\">일반 영상 링크</a><button id=\"morphe719Copy\" type=\"button\">주소 복사</button></div><textarea id=\"morphe719Text\" rows=\"2\" readonly aria-label=\"선택 구간 영상 주소\"></textarea><small id=\"morphe719Status\" role=\"status\">휴대폰에 이미 설치한 앱으로 영상 링크를 전달합니다. 반복 종료 시각은 외부 앱에서 직접 설정하세요.</small>';",
 " host.after(box);",
 " const el=id=>document.getElementById(id),status=el('morphe719Status'),field=el('morphe719Text');",
 " const video=D.youtubeId;if(!/^[A-Za-z0-9_-]{11}$/.test(video))throw Error('invalid reference video');",
 " const times=()=>{const line=S.activeLyricLine?.song===S.songKey?S.activeLyricLine:null;return line?[Number(line.start),Number(line.end)]:curRange()};",
 " const web=t=>'https://www.youtube.com/watch?v='+video+(t>0?'&t='+Math.floor(t)+'s':'');",
 " const intent=t=>'intent://www.youtube.com/watch?v='+video+(t>0?'&t='+Math.floor(t)+'s':'')+'#Intent;scheme=https;package=app.morphe.android.youtube;S.browser_fallback_url='+encodeURIComponent(web(t))+';end';",
 " function refresh(){const r=times(),t=Math.max(0,Number(r[0])||0);el('morphe719Full').href=intent(0);el('morphe719Link').href=intent(t);el('morphe719Web').href=web(t);field.value=web(t)+'\\n선택 구간 '+t.toFixed(1)+' ~ '+Number(r[1]).toFixed(1)+'초';return web(t);}",
 " function handoff(e){refresh();if(S.recording||S.recordPreparing){e.preventDefault();status.textContent='먼저 녹음을 종료하세요.';return;}window.zzBackgroundDeactivate?.();window.zzStopAllPractice?.();pausePlayback();try{S.yt?.pauseVideo?.()}catch{};S.pending=null;S.segment=false;for(const a of document.querySelectorAll('audio,video'))try{a.pause()}catch{};status.textContent='앱 열기 요청 · 실제 앱 전환은 휴대폰에서 확인하세요.';}",
 " for(const id of ['morphe719Full','morphe719Link','morphe719Web']){const a=el(id);a.addEventListener('pointerdown',refresh);a.addEventListener('click',handoff);}",
 " el('morphe719Copy').onclick=async()=>{const url=refresh();try{await navigator.clipboard.writeText(url);status.textContent='영상 주소 복사 완료';}catch{field.focus();field.select();status.textContent='주소를 길게 눌러 복사하세요.';}};",
 " document.addEventListener('change',refresh);refresh();",
 "})();"
 ].join('\n');
 html=html.slice(0,a)+block+html.slice(b);
 if(html.match(re)[1]!==data)throw Error('analysis changed');
 let scripts=0;for(const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)){if(/application\/json|src=/.test(m[1]))continue;new Function(m[2]);scripts++;}
 return {html,scripts,patches:1};
}
