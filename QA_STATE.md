# QA 상태 — 2026-12-06 KST
- 기준 성공본: https://vocal-zzig-woody-ytfix.vercel.app/ (사용자 이전 재생 성공 확인, 이번 클라우드 재생 미확인)
- 테스트 커밋: 7d912d8d24f5b2b1e135b4301f7ae982bed4108c
- 실행: https://github.com/totorow88/vocal-zzig/actions/runs/47628116998
- 결과: FAIL / 7개 통과, 실제 YouTube 재생 1개 실패.
- 정상 대조군: 시계 4→8, 일시정지 및 재접속 저장 통과.
- 고장 대조군: 시계 0→0, 게이트 차단 성공.
- 실제 앱 HTTP 200, 영상 ID azVyFDYb7oQ, 10챕터/29이벤트, 버튼 고유성, 챕터 0.0→12.8→0.0, JS 오류 0 통과.
- 유튜브: 오류 150, iframe 실제 문구 Sign in to confirm you’re not a bot. GitHub 클라우드에서도 재생 차단. 우회 금지.
- 로컬 ChatGPT 실행환경: Chromium 설치 확인, localhost/가상 URL navigation 관리자 정책 차단 및 외부 DNS 불가.
- 비용: 기존 공개 GitHub 저장소의 표준 Ubuntu runner 사용. 유료 runner/플랜/결제 변경 없음. Vercel 비용 조회 404로 추가 샌드박스 실행 보류.
- 증거 ZIP: https://github.com/totorow88/vocal-zzig/actions/runs/47628116998/artifacts/15979030354 (7일 보관)
- 미결: 실제 기기 재생, 마이크/녹음/피치/반복 테스트, 소스 커밋→미리보기 배포→통과 시 승격 자동 연계. 현재 workflow는 실서비스 읽기 전용 검사이며 자동 배포 게이트가 연결된 것은 아님.
- 다음: 테스트 브랜치에서 성공본 소스 관리 체계 확립, 가짜 YouTube API로 제어 로직 독립 검사 및 실제 음원 브라우저 테스트, 기기 의존 항목 별도 확인. 실패 또는 미검증 상태로 운영 배포 덮어쓰기 금지.

## 2026-12-06 — 우디 재생 상태 회귀검증
- 기준본 검사: https://github.com/totorow88/vocal-zzig/actions/runs/47643143571 — 9 PASS, 1 FAIL. 오류 150 이후 직전 재생 성공 문구가 남는 결함 재현.
- 수정 후보: 993affadf1c5d5b1763a0ca57793e5f07eb43a77, workflow 내부 정확히 4곳 패치. 운영 HTML/배포 미변경.
- 재검증: https://github.com/totorow88/vocal-zzig/actions/runs/47643236843 — 11/11 PASS. 12개 inline 스크립트 문법 검사, studio-data 원문 일치, 합성 WAV 실제 재생 0.302742→0.754998초, 일시정지 0.788088초 유지, 오류 문구 초기화, 재연결 새 플레이어/미확인, 챕터 이동, 가사 47줄, 반복 토글, MR 없는 녹음 차단, JS 오류 0.
- 범위: 가짜 YouTube API + 실제 브라우저 합성 음원. 실제 YouTube 원곡 재생, 실제 구간 반복, 마이크 녹음/피치 검증은 미완료. 무료 Vercel 사용량/비용 확인 불가로 신규 배포하지 않음.
- 다음: 검증 후보를 독립 프리뷰로 배포할 수 있는 무료 한도 확인 후 프리뷰 테스트; 실제 유튜브 검증 막히면 운영본 유지. 구간 반복 시간 및 로컬 음원 녹음/피치 테스트 추가.

## 2026-12-07 — 갤럭시 워치 미디어 제어
- 기존 운영본 https://vocal-zzig-woody-ytfix.vercel.app/ 유지.
- 워치 검증용 별도 배포: https://vocal-zzig-woody-watch.vercel.app/ / dpl_3FrTZW9BKanPcHZNKyRLQQeFgAr4 READY. HTML 정확히 일치, JS 동일, HTTP 200.
- 패치: qa/woody-watch-patch.js, 검증 커밋 ba4003a3f117e81d2e723a421fff652ce8497bea. Android MediaSession play/pause/stop 등록. Pause는 현재 위치 유지, play는 위치 변경 없이 재개, stop은 위치 유지+활성 구간 종료. 녹음 중 제어 차단. 기존 분석 데이터 보존.
- 1차/2차/3차 검사에서 정지 위치 재설정 문제 발견, 불필요한 seek 제거. 최종 https://github.com/totorow88/vocal-zzig/actions/runs/47783397659 — 14/14 PASS. 합성 음원 재개 0.419230→0.825982초, 정지 0.827307→0.828292초 유지, seek 수 4→4. 실제 Chromium/MediaSession 등록 후 캡처한 콜백 직접 호출, YouTube API 대조 모형 사용.
- 미결: 실제 Galaxy Watch → Android → YouTube iframe 명령 전달 및 실영상 재생, 화면 꺼짐 상태, 기기 Stop 버튼 노출 여부. 클라우드 검증을 실제 기기 검증으로 간주하지 않음. 별도 유료 서비스 추가 없음. 기존 도메인 브라우저 저장 데이터는 새 도메인에 자동 이전되지 않음.

## 2026-12-07 — 화면 꺼짐용 로컬 오디오
- 별도 시험 배포: https://vocal-zzig-woody-background.vercel.app/ / dpl_3Qx1y4WZyuMFTZEB3Wc6A6V7V3e9 READY. 기존 우디/워치 배포 유지. 검증한 패치 HTML과 배포 응답 원문 일치, JS 동일, 5개 HTTP 200.
- 소스 qa/woody-background-patch.js, 검증 커밋 d761d0645afe997338c7b421009f2728a6ad3a2b. 기존 모바일에서 숨겨졌던 bg718 기능을 상단으로 이동. 사용자 권한 있는 로컬 파일만 선택, 전체곡/선택구간/일시정지/정지, MediaSession, 실제 WAV 구간 native loop. 유튜브와 로컬 재생 분리. 서버 업로드 및 유튜브 제한 우회 없음.
- 실제 Chromium 회귀검사 https://github.com/totorow88/vocal-zzig/actions/runs/47792294730 — 20/20 PASS. 합성 244초 WAV 0.208606→0.610210초, 일시정지 0.611990 유지→재개 1.037845초, 1.2초 클립 끝에서 0.065029초로 반복, 정지 시 0.066067초 유지, 유튜브 대조 모형으로 전환 시 로컬 음원 정지, JS 오류 0. studio-data 원문 보존.
- 미결: 실제 휴대폰 화면 잠금/절전/갤럭시 워치 전달, 유튜브 실제 영상은 클라우드에서 미검증. 유튜브 임베드 백그라운드 재생은 공식 API 정책상 지원하지 않음. 로컬 파일은 새로고침 시 다시 선택, 다른 도메인의 저장 기록 자동 이전 안 됨. 추가 유료 플랜 신청 없음; 무료 한도 사용량/청구액 자체는 확인 불가.

## 2026-12-07 — 모바일 모르페 앱 링크 전달
- 사용자 실기기 확인: 휴대폰 화면을 끄면 기존 웹 재생 정지. 사용 중인 모르페 앱은 화면 꺼짐 재생이 정상이라고 보고함. 기존 로컬 웹 백그라운드 후보를 실기기 PASS로 간주하지 않음.
- 별도 시험 배포 https://vocal-zzig-woody-morphe.vercel.app/ / dpl_7rsdn6uUtvpGPFfvHeXQVkj41ksY READY. HTML 검증 후보와 일치, 자산 동일, HTTP 200 5건. 기존 주소 유지.
- 소스 qa/woody-morphe-handoff.js / 검증 커밋 7eced88c8a3d3d314d931ef39c3081b34352ef4b. 상단에 전체곡/선택 구간 열기, 일반 HTTPS 링크, 주소 복사. 기존에 설치된 앱에 공개 영상 URL을 Android 표준 Intent로 전달. 시작 시각은 초 단위 내림, 종료 시각·반복·실제 백그라운드 재생 제어는 외부 앱 담당. 앱 패키지는 공식 문서에 기재된 app.morphe.android.youtube. 앱 수정이나 제한 우회 코드는 추가하지 않음.
- Chromium 자동 검사 https://github.com/totorow88/vocal-zzig/actions/runs/47793626116 — 24/24 PASS. 기존 20개 및 모바일 패널, 전체곡 Intent, 12.8초 선택→12초 링크/fallback, 전환 클릭 시 브라우저 오디오 정지 검증. 실제 Android 앱 호출 및 잠금 화면 재생은 미확인. 다음: 실기기에서 앱 열림/재생 확인 후 필요 시 기본 링크 설정 및 패키지 차이 확인.

## 2026-12-07 — 우디 기존 웹 화면에 음원 저장 앱 공유 연동
- 사용자 APK 실행 화면 확인. 별도 찍찍이 앱 대신 기존 우디 웹 화면에 주소 입력/음원 저장 버튼 요청.
- 워치 정상 배포 기반 별도 후보 https://vocal-zzig-woody-download.vercel.app/ / dpl_EaSQUMmM9uGYPhQRrMR3AtyomYDG READY. 기존 배포 불변. 원본 HTML에 독립 스크립트 1개 추가, 기존 분석 원문 유지. 배포 HTML 후보 일치, JS 동일, 5 URL HTTP 200.
- 소스 qa/woody-download-share.js, 커밋 c58c45d711192d8a2aa62bcabbcea343fc611124. 기본 우디 URL, 다른 YouTube URL 입력 및 검증/정규화, Android Web Share API로 URL 텍스트 전달, 취소 처리, 복사 fallback, 공식 YTDLnis/Seal 설치 링크. 사용자 선택·권한 있는 음원만 저장 안내. 웹 자체 추출 및 외부 앱 강제 실행은 구현하지 않음.
- Chromium 검사 https://github.com/totorow88/vocal-zzig/actions/runs/47826789071 20/20 PASS, 공유 API는 mock으로 정확한 payload 확인. 실제 앱 선택, 다운로드/파일 재생은 실기기 미검증. 외부 앱에서 MP3/M4A 선택 및 저장 후 기기 플레이어 재생. 다른 영상 입력은 우디 분석 데이터 변경하지 않음.

## 2026-12-08 — YTDLnis 원터치 연동
- 사용자 YTDLnis 1.9.1.1 설치 화면 확인. 공유 목록 선택 없이 버튼 하나로 오디오 저장 요청.
- 해당 버전 AndroidManifest.xml ShareActivity의 HTTPS VIEW/BROWSABLE youtube.com 지원 및 ShareActivity.kt에서 TYPE 문자열과 BACKGROUND Boolean 처리 확인. Chrome 표준 Intent 링크, 공식 앱 패키지, 오디오/백그라운드 요청. MP3 형식은 앱의 기본 설정에 따름. 다운로드 권한 있는 음원에 사용.
- 소스 qa/woody-one-tap.js, 검증 커밋 c52d657d962813ac1c2a8a7556f82c790f053657, 실행 https://github.com/totorow88/vocal-zzig/actions/runs/47857081492 — 20/20 PASS. 실제 Chromium 클릭에서 intent URL 정확성, 다른 URL, 위조 호스트 거절, 복사, fallback과 기존 앱 회귀 확인. 실제 Android 외부 앱 호출·음원 저장은 미검증.
- 동일 프로젝트에 https://vocal-zzig-woody-download.vercel.app/one-tap.html 추가, dpl_AAvPtev2nW2yBmx5LyBWBtE1Bs1h READY. 기존 index.html은 기존 공유 버튼 그대로. 후보 HTML과 배포 응답 완전 일치, 4개 URL HTTP200 확인. 기존 분석/워치/백업 앱 유지. 이전 배포 dpl_EaSQUMmM9uGYPhQRrMR3AtyomYDG 보존.
- 다음: 사용자 기기에서 원터치 요청 이후 YTDLnis 알림/다운로드 파일 확인. 브라우저 외부 호출 차단 또는 초기 앱 설정/권한 문제 발생 시 fallback 표시; 실제 저장 미확인 상태를 성공으로 표현하지 않음.
