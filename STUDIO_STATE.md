# 모바일 보컬 스튜디오 v1 — 2026-12-08
- 사용자 요구: 기존 우디 고정 화면에서 불필요한 기능을 없애고, 새로운 음원에 따라 곡 제목·파형·음정이 실제로 변경되는 모바일 연습실.
- 배포: https://vocal-zzig-mobile-studio.vercel.app/ (dpl_3tRV7DscpeaBYU4GkUG25DH2p54A, READY). HTTP 200, 검증한 GitHub HTML과 응답 완전 일치. 기존 우디 원터치 주소 HTTP 200, 기존 배포 수정 없음.
- 소스: mobile-studio/index.html, 검증 커밋 0c29dc3e3790a17ea8a87ac55c1021fd47badf56. 기존 UI/데이터 덮어쓰기 없음.
- 기능: 기존 YTDLnis 직접 호출, 로컬 음원 선택 및 제목 수정, 실제 파형, YIN 기반 피치 추정(8kHz, 20ms hop, 65~900Hz), 확대/축소, 시간 이동 및 재생 커서, 구간 반복, 재생 속도, 녹음 및 내 파일 음정 비교, 녹음 파일 저장. 오디오 서버 업로드 없음.
- 검증: https://github.com/totorow88/vocal-zzig/actions/runs/47867337046 — 14/14 PASS. 첫 실행 47867190027은 ffmpeg 미설치로 시험 시작 전 FAIL, 설치 후 재시험. 440Hz WAV MIDI 69.025, 330Hz Opus MIDI 64.033, 261.626Hz 녹음 파일 MIDI 60.004. 무음 피치 0, 손상 파일 거부, 실제 시간 진행/정지/반복, 줌 및 이동, 파일 교체, 브라우저 마이크 녹음 Blob 생성, 360px 화면 가로 넘침 없음, JS 오류 0. 마이크 테스트는 가상 입력으로 녹음 경로만 검증(피치 0). 실기기 아님.
- 미결: 실제 전상근/우디 원곡 혼합음 피치 정확도 및 실제 갤럭시 마이크/화면 잠금/워치/YTDLnis 호출. 보컬 분리 및 가사 싱크 미구현. 반주 포함 피치는 추정이며 가수 보컬로 단정 금지. 사용자가 로컬 파일 선택 필요, 페이지 새로고침 시 음원 재등록. 녹음 비교는 선택 시작 위치 정렬, 녹음 지연 자동 보정 없음. 공개 GitHub 무료 runner 사용, Vercel 사용량 자체 미확인, 추가 유료 서비스 신청 없음.
- 다음: 사용자 실제 OPUS 파일에서 제목·파형·피치 확인 후 보컬 단독 분리/피치 정확도 검증을 우선. 정상 후보 유지하며 추가 브랜치에서 작업.

## 파일 선택기 수정 — 2026-12-08
- 실기기 화면: 사진/동영상 선택창만 열리고 음원 접근 불가. 원본 accept에 video/webm 포함 및 내장 브라우저 선택기 분기 가능성. 기기 내부 원인 확정은 아님.
- 커밋 39989a1a32271f3bed85b416509f6a763f9f4e37: 두 file input에서 accept 제거, 선택 후 실제 디코딩 검증 유지, 폴더 및 오류 안내 개선. 문법/파일 입력 조건 검증 완료.
- 회귀 테스트 https://github.com/totorow88/vocal-zzig/actions/runs/47868505275 : 실행 중, FFmpeg 설치 단계. 운영본 유지. 완료 확인 후 결과에 따라 반영. 실제 갤럭시 파일 선택창 확인 필요.

- 실기기 시험용 별도 주소 https://vocal-zzig-mobile-filetest.vercel.app/ / dpl_22FGmNGHHArWrmiU4T8Kk6D9q9xw READY, HTTP200 및 후보 HTML 완전 일치 확인. 기존 운영본은 교체하지 않음. 회귀 검사 상태 completed/success. 실제 삼성 파일 선택기 동작 미검증.
2026-12-07T16:38:14.4558447Z {"name":"empty-state-no-fake-data","pass":true,"evidence":{"title":"음원을 선택하세요","status":"다운로드 → YTDLnis → Audio 폴더에서 선택하세요. 음원은 기기에서만 분석합니다.","median":null,"time":0,"paused":true,"span":12,"vstart":0,"voice":null,"rec":false}}
2026-12-07T16:38:14.6188234Z {"name":"first-real-wav-pitch","pass":true,"evidence":{"title":"First A4","status":"분석 완료 · 측정 피치 398개","duration":8,"points":398,"median":69.02536387676571,"peak":1600,"time":0,"paused":true,"span":8,"vstart":0,"voice":null,"rec":false}}
2026-12-07T16:38:15.3910078Z {"name":"real-playback","pass":true,"evidence":{"a":{"title":"First A4","status":"분석 완료 · 측정 피치 398개","duration":8,"points":398,"median":69.02536387676571,"peak":1600,"time":0.312391,"paused":false,"span":8,"vstart":0,"voice":null,"rec":false},"b":{"title":"First A4","status":"분석 완료 · 측정 피치 398개","duration":8,"points":398,"median":69.02536387676571,"peak":1600,"time":0.348532,"paused":true,"span":8,"vstart":0,"voice":null,"rec":false},"c":{"title":"First A4","status":"분석 완료 · 측정 피치 398개","duration":8,"points":398,"median":69.02536387676571,"peak":1600,"time":0.348532,"paused":true,"span":8,"vstart":0,"voice":null,"rec":false}}}
2026-12-07T16:38:15.4693083Z {"name":"zoom-pan","pass":true,"evidence":{"a":4,"b":2,"c":8}}
2026-12-07T16:38:15.5825118Z {"name":"second-opus-replaces-song","pass":true,"evidence":{"title":"Second E4","status":"분석 완료 · 측정 피치 398개","duration":7.999977324263039,"points":398,"median":64.03258429619187,"peak":1600,"time":0,"paused":true,"span":7.999977324263039,"vstart":0,"voice":null,"rec":false}}
2026-12-07T16:38:16.8194416Z {"name":"loop-actual-time-wrap","pass":true,"evidence":0.5}
2026-12-07T16:38:16.8990646Z {"name":"voice-overlay-real-pitch","pass":true,"evidence":{"title":"Second E4","status":"분석 완료 · 측정 피치 398개","duration":7.999977324263039,"points":398,"median":64.03258429619187,"peak":1600,"time":0.519174,"paused":true,"span":7.999977324263039,"vstart":0,"voice":{"offset":0.5,"n":198,"median":60.003877726930654},"rec":false}}
2026-12-07T16:38:17.2170215Z {"name":"mine-playback","pass":true,"evidence":0.209462}
2026-12-07T16:38:18.8014745Z {"name":"microphone-real-recording","pass":true,"evidence":{"title":"Second E4","status":"분석 완료 · 측정 피치 398개","duration":7.999977324263039,"points":398,"median":64.03258429619187,"peak":1600,"time":0.5,"paused":true,"span":7.999977324263039,"vstart":0,"voice":{"offset":0.5,"n":0,"median":null},"rec":false}}
2026-12-07T16:38:18.8497568Z {"name":"silence-negative-control-clears-voice","pass":true,"evidence":{"title":"Silence","status":"분석 완료 · 신뢰할 만한 유성음 없음","duration":3,"points":0,"median":null,"peak":600,"time":0,"paused":true,"span":3,"vstart":0,"voice":null,"rec":false}}
2026-12-07T16:38:18.8756713Z {"name":"invalid-file-rejected","pass":true,"evidence":{"title":"음원 불러오기 실패","status":"음원 파일을 열 수 없습니다. MP3·OPUS·M4A·WAV 파일인지 확인하세요. (Unable to decode audio data)","median":null,"time":0,"paused":true,"span":3,"vstart":0,"voice":null,"rec":false}}
2026-12-07T16:38:18.8904420Z {"name":"download-intent","pass":true,"evidence":"intent://www.youtube.com/watch?v=M7lc1UVf-VE#Intent;scheme=https;action=android.intent.action.VIEW;package=com.deniscerri.ytdl;S.TYPE=audio;B.BACKGROUND=true;S.browser_fallback_url=https%3A%2F%2Fstudio.qa%2F%3Fv%3DM7lc1UVf-VE%26downloadFallback%3D1;end"}
2026-12-07T16:38:19.0686149Z {"name":"layout-mobile","pass":true,"evidence":{"scroll":360,"width":360,"pitch":326}}
2026-12-07T16:38:19.0687124Z {"name":"no-js-errors","pass":true,"evidence":[]}