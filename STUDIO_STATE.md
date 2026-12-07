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
## 2026-12-08 — 파일 선택 경로 재구성
- 실기기 재현: accept 제거 버전도 Chrome에서 사진/동영상/카메라만 표시. 기존 파일 입력 방식 실패 확정. 유사 Chromium 이슈 https://issuetracker.google.com/issues/428394446 ; Chrome 132+ Android File System Access 지원 https://developer.chrome.com/blog/new-in-chrome-video-q1-2025 . 실제 OS 내부 원인 미확정.
- 커밋 26f607f1f3954561fe8c0d53e499c48fe3c0d143, 검증 커밋 6290eab4f0b8643600a39355756c8f8af6b09984. 기본 버튼 showOpenFilePicker({multiple:false}), read-only showDirectoryPicker 및 Audio 폴더 목록/곡 선택/갱신 추가. 기존 input은 명시적 보조 경로만. 취소/권한 거부 후 기존 곡 유지. 기존 피치·재생·녹음 코드 보존. 폴더 권한은 세션 내에서만 유지.
- 회귀 47874532078 SUCCESS(14/14), 직접 파일/폴더 47874702739 SUCCESS(10/10), HTTPS Chromium API 존재, mock 파일 핸들→실제 440Hz/330Hz WAV 분석, 파일 교체 MIDI 69.025→64.033, 취소/거부/미지원 분기 및 읽기 전용 폴더, JS 오류 0. OS 선택기 실제 호출은 모의 핸들 테스트로 검증되지 않음.
- 배포 https://vocal-zzig-mobile-filetest.vercel.app/ dpl_X8oFtAzzsRfepvERfxJwponSfZaF READY, HTTP200 및 GitHub 원문 동일. 이전 버전은 /legacy.html 및 기존 deployment ID로 보존. 본래 모바일 스튜디오/우디 주소 미변경. 추가 유료 서비스 신청 없음.
- 다음: 실제 갤럭시에서 직접 열기/폴더 연결 확인. 두 API 모두 실패할 경우 이미 실기기 실행 확인한 네이티브 앱의 ACTION_OPEN_DOCUMENT 기반 파일 전달로 전환, 브라우저 accept 수정 반복 금지. 실제 기기 파일 선택 성공 선언 금지.

## 2026-12-08 — 실기기 음원 분석 성공 / 저장 및 AI 보컬 분리
- 사용자 실기기 캡처로 OPUS 3:42, 3770KB, 2536 측정 피치 및 재생 확인. 실제 원곡 혼합 피치의 정확도는 미확정.
- 저장·파형 수정 커밋 c8f8778d812c8f9602e68adb53717913219895ea: IndexedDB 마지막 음원/분석/내 녹음, 위치·범위·속도 저장/복원, 스테레오 peak 집계, 파형과 피치 시간축 정렬, 현재 구간 피치 범위. 회귀 47880656932 SUCCESS.
- MDX 분리 커밋 d22643896634ba018b8b7f130ea3d0e613172dcd, 엔진 9e30bddad27ae65f8f92245912496b41b689a4ad, 최종 시험 커밋 29415302b9615e57e973e1c2f10a277e49ab5844. web-audio-separation@0.3.0, onnxruntime-web@1.29.0, UVR-MDX-NET-Voc_FT (~67MB). 원곡/가수 보컬/반주 선택, 분리 보컬 피치, WAV 저장, IndexedDB 분리 결과 복원. 기기 내 연산, 모델·런타임 외부 다운로드, 사용자 음원 서버 전송 없음.
- 검증: 47881150906 기존 회귀 SUCCESS; 47881292321 실제 ONNX CPU/WASM 모델 테스트 SUCCESS 6/6. 2초 합성 스테레오 WAV에서 서로 다른 2초 WAV 각 352844 bytes, 에너지 차이, 9개 피치, 반주 선택 시 보컬 피치 유지, 음원/분리파일 재접속 복원, JS 오류 0. 합성음 시험이므로 실제 노래에서의 분리 품질은 미검증. GPU 사용 불가로 CPU 실행. Blob 취소 로그는 소스 교체 중 발생.
- 배포 https://vocal-zzig-mobile-filetest.vercel.app/ dpl_QphEPu64f2T19SN3SgvozEHXA4ED READY, index/engine/backup/legacy HTTP200, 새 HTML 및 엔진 GitHub 원문 동일, COOP same-origin / COEP require-corp 확인. 이전 파일 선택 성공본 /pre-stems.html 및 이전 deployment dpl_X8oFtAzzsRfepvERfxJwponSfZaF 보존. 기존 도메인 유지.
- 미결: 실제 갤럭시 3분 이상 노래 전체 분리의 속도·메모리·정확도, 외부 다운로드 앱 및 파일 선택기 COOP/COEP 영향, 백그라운드 동작. 한 번 새로 음원을 선택해야 이전 미저장 음원이 저장됨. 저장소 정리 시 삭제 가능. 추가 유료 서비스 신청 없음. 다음: 실기기 분리 결과 확인, 실패 로그에 따라 최적화. 실제 보컬 품질을 단정하지 않음.
