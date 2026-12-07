function patchShare(html){
 const re=/<script id="studio-data" type="application\/json">([\s\S]*?)<\/script>/;
 const before=html.match(re)[1];
 const marker='</body></html>';
 if(html.split(marker).length!==2)throw Error('unexpected document boundary');
 const script=[
 "(function(){",
 " const host=document.querySelector('header.topbar');if(!host)throw Error('topbar missing');",
 " const el=document.createElement('section');el.id='zzDownloadShare';el.style.cssText='margin:8px auto;padding:10px;max-width:1050px;border:1px solid #426482;border-radius:12px;background:#132337';",
 " el.innerHTML='<strong>음원 저장 앱 연동</strong><div style=\"display:flex;gap:6px;margin-top:6px\"><input id=\"zzDownloadUrl\" type=\"url\" aria-label=\"영상 주소\" style=\"flex:1;min-width:0;width:100%;padding:9px;border-radius:6px;background:#0a1627;color:white;border:1px solid #52718c\" placeholder=\"유튜브 주소\"><button type=\"button\" id=\"zzDownloadGo\" class=\"primary\">음원 저장</button></div><div style=\"display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:6px;font-size:12px\"><button type=\"button\" id=\"zzDownloadCopy\" class=\"subtle small\">주소 복사</button><a href=\"https://github.com/deniscerri/ytdlnis/releases/latest\" target=\"_blank\" rel=\"noopener\">YTDLnis 설치</a><a href=\"https://github.com/JunkFood02/Seal/releases/latest\" target=\"_blank\" rel=\"noopener\">Seal 설치</a></div><p id=\"zzDownloadState\" role=\"status\" style=\"font-size:12px;margin:5px 0 0\">사용 권한이 있는 음원만 저장하세요. 공유 목록에서 설치된 다운로드 앱을 선택합니다.</p>';",
 " host.after(el);const $=id=>document.getElementById(id),field=$('zzDownloadUrl'),status=$('zzDownloadState');",
 " const ref=JSON.parse(document.getElementById('studio-data').textContent).youtubeId;field.value='https://www.youtube.com/watch?v='+ref;",
 " function canonical(){let u;try{u=new URL(field.value.trim())}catch{throw Error('올바른 유튜브 주소를 입력하세요.')}if(u.protocol!=='https:'||u.username||u.password||u.port)throw Error('HTTPS 유튜브 주소만 지원합니다.');let id='';const h=u.hostname.toLowerCase();if(h==='youtu.be')id=u.pathname.split('/')[1]||'';else if(['youtube.com','www.youtube.com','m.youtube.com','music.youtube.com'].includes(h)){id=u.pathname==='/watch'?u.searchParams.get('v')||'':/^\\/(shorts|live|embed)\\//.test(u.pathname)?u.pathname.split('/')[2]||'':'';}if(!/^[a-zA-Z0-9_-]{11}$/.test(id))throw Error('유튜브 영상 주소를 확인하세요.');return 'https://www.youtube.com/watch?v='+id;}",
 " async function copy(url){try{await navigator.clipboard.writeText(url);status.textContent='주소 복사 완료 · 다운로드 앱에 붙여넣으세요.';}catch{field.value=url;field.focus();field.select();status.textContent='선택된 주소를 길게 눌러 복사하세요.';}}",
 " $('zzDownloadCopy').onclick=async()=>{try{await copy(canonical());}catch(e){status.textContent=e.message;}};",
 " $('zzDownloadGo').onclick=async()=>{let url;try{url=canonical();}catch(e){status.textContent=e.message;return;}if(typeof navigator.share!=='function'){await copy(url);return;}try{await navigator.share({text:url});status.textContent='공유 전달 요청 완료 · 다운로드 앱에서 오디오 형식을 선택하세요. 저장 완료 여부는 앱에서 확인합니다.';}catch(e){if(e.name==='AbortError'){status.textContent='공유 취소 · 다시 눌러 선택하세요.';return;}await copy(url);}};",
 "})();"
 ].join('\n');
 new Function(script);
 html=html.replace(marker,()=>'<script id="zzDownloadShareScript">'+script+'</script>'+marker);
 if(html.match(re)[1]!==before)throw Error('analysis changed');
 return {html,scripts:1,patches:1};
}