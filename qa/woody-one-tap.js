function patchOneTap(html){
 const marker='<script id="zzDownloadShareScript">';
 const a=html.indexOf(marker),b=html.indexOf('</script>',a);
 if(a<0||b<0||html.split(marker).length!==2)throw Error('unexpected download script');
 const data=html.match(/<script id="studio-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
 let s=html.slice(a+marker.length,b);
 function edit(from,to){if(s.split(from).length!==2)throw Error('UNEXPECTED '+from);s=s.replace(from,()=>to);}
 edit('<button type="button" id="zzDownloadGo" class="primary">음원 저장</button>','<a id="zzDownloadGo" class="primary" href="#" style="display:flex;align-items:center;justify-content:center;white-space:nowrap;padding:10px 12px;border-radius:7px;text-decoration:none;background:#246c9b;color:white;font-weight:700">음원 자동 저장</a>');
 edit('공유 목록에서 설치된 다운로드 앱을 선택합니다.','버튼을 누르면 YTDLnis에 오디오 저장을 직접 요청합니다. 저장 형식은 앱의 기본 설정을 사용합니다.');
 const old=s.split('\n').find(x=>x.includes("$('zzDownloadGo').onclick=async"));
 if(!old)throw Error('missing original handler');
 edit(old,[
 " const go=$('zzDownloadGo');",
 " function makeIntent(url){const u=new URL(url);const fallback=new URL(location.origin+location.pathname);fallback.searchParams.set('downloadFallback','1');fallback.searchParams.set('v',u.searchParams.get('v'));return 'intent://'+u.host+u.pathname+u.search+'#Intent;scheme=https;action=android.intent.action.VIEW;package=com.deniscerri.ytdl;S.TYPE=audio;B.BACKGROUND=true;S.browser_fallback_url='+encodeURIComponent(fallback.href)+';end';}",
 " function refresh(){try{go.href=makeIntent(canonical());return true;}catch(e){go.href='#';return false;}}",
 " field.addEventListener('input',refresh);",
 " go.addEventListener('click',e=>{if(!refresh()){e.preventDefault();status.textContent='유효한 유튜브 영상 주소를 입력하세요.';return;}status.textContent='YTDLnis에 오디오 저장 요청 · 완료 여부는 다운로드 알림에서 확인하세요.';});",
 " const p=new URLSearchParams(location.search);if(p.get('downloadFallback')==='1'){const id=p.get('v')||'';if(/^[a-zA-Z0-9_-]{11}$/.test(id))field.value='https://www.youtube.com/watch?v='+id;status.textContent='직접 앱 호출이 제한됐습니다. Chrome에서 다시 시도하거나 주소 복사를 사용하세요.';history.replaceState(null,'',location.pathname);}",
 " refresh();"
 ].join('\n'));
 new Function(s);
 html=html.slice(0,a+marker.length)+s+html.slice(b);
 if(html.match(/<script id="studio-data" type="application\/json">([\s\S]*?)<\/script>/)[1]!==data)throw Error('analysis modified');
 return {html,scripts:1,patches:3};
}
