// Exact-match patch for Woody production dpl_23sJc8fqEhAJ8QMgBjGEnh1AL5y1
function patchWatch(html){
 const re=/<script id="studio-data" type="application\/json">([\s\S]*?)<\/script>/;
 const data=html.match(re)[1];
 const bridge=`
// Galaxy Watch / Android media controls for the original YouTube player.
function zzWatchMedia(state){
 const ms=navigator.mediaSession;if(!ms||S.recording||S.recordPreparing||S.mrActiveVideo)return;
 try{if(typeof MediaMetadata!=='undefined')ms.metadata=new MediaMetadata({title:D.title,artist:'우디',album:'보컬 찍찍이'});}catch{}
 const action=(name,fn)=>{try{ms.setActionHandler(name,fn)}catch{}};
 const allowed=()=>S.source==='youtube'&&S.ytReady&&!S.ytError&&!S.recording&&!S.recordPreparing&&!S.mrActiveVideo;
 action('play',()=>{if(!allowed())return;S.pending=null;try{S.yt.playVideo();announce('미디어 컨트롤 · 이어서 재생 요청');}catch(e){announce('재생 오류: '+e.message,true)}});
 action('pause',()=>{if(!allowed())return;pausePlayback();announce('미디어 컨트롤 · 일시정지');});
 action('stop',()=>{if(!allowed())return;const start=S.activeLyricLine?.song===S.songKey?Number(S.activeLyricLine.start)||0:Number(curRange()[0])||0;pausePlayback();S.segment=false;try{S.yt.seekTo(start,true)}catch{};announce('미디어 컨트롤 · 정지');});
 try{ms.playbackState=state;}catch{}
}
`;
 const changes=[
 ["function playbackError(e){","function playbackError(e){ const proof=document.getElementById('zzPlaybackProof');if(proof)proof.textContent='재생 실패 · 미확인';try{if(navigator.mediaSession)navigator.mediaSession.playbackState='none'}catch{};"],
 ["function zzReconnectYoutube(){","function zzReconnectYoutube(){const proof=document.getElementById('zzPlaybackProof');if(proof)proof.textContent='재연결 중 · 재생 미확인';"],
 ["function createPlayer(){if(!S.ytApi||!window.YT?.Player||S.yt)return;","function createPlayer(){if(!S.ytApi||!window.YT?.Player||S.yt)return;const proof=document.getElementById('zzPlaybackProof');if(proof)proof.textContent='실제 재생 미확인';"],
 ["S.segment=segment;S.activeRange=segment?range:[0,dur];if(S.source==='youtube'){try{S.yt.unMute?.();","S.segment=segment;S.activeRange=segment?range:[0,dur];if(S.source==='youtube'){try{const proof=document.getElementById('zzPlaybackProof');if(proof)proof.textContent='재생 요청 · 확인 중';S.yt.unMute?.();"],
 ["else S.playing=true;}if(e.data===YT.PlayerState.PAUSED){S.playing=false;}if(e.data===YT.PlayerState.ENDED){S.playing=false;","else {S.playing=true;zzWatchMedia('playing');}}if(e.data===YT.PlayerState.PAUSED){S.playing=false;zzWatchMedia('paused');}if(e.data===YT.PlayerState.ENDED){S.playing=false;zzWatchMedia('paused');"],
 ["zzLoadYoutubeApi();\nlet zzLastYt=0;",bridge+"\nzzLoadYoutubeApi();\nlet zzLastYt=0;"]
 ];
 for(const [from,to] of changes){if(html.split(from).length!==2)throw Error('UNEXPECTED: '+from);html=html.replace(from,()=>to)}
 if(html.match(re)[1]!==data)throw Error('analysis modified');
 let scripts=0;for(const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)){if(/application\/json|src=/.test(m[1]))continue;new Function(m[2]);scripts++}
 return {html,scripts,patches:changes.length};
}
