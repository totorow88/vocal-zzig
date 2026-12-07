# Native Android audio — 2026-12-07
- 원본 웹앱 변경 없음. 독립 브랜치 qa/android-native-audio-20261207.
- APK 빌드 커밋 126eee16004728f056d607d079e30259dbd2ad79, 실행 https://github.com/totorow88/vocal-zzig/actions/runs/47794980123
- 빌드 및 apksigner 검증 통과. ZIP artifact 16047314094, APK SHA256 eca96e2ebace93b3a237e8840e2b5e6f3a5921b10fabb8a0541bc9772313902a. artifact에서 추출한 APK ZIP 무결성 및 SHA 일치 확인.
- Android MediaPlayer foregroundServiceType mediaPlayback, partial wake lock, MediaSession, 로컬 SAF 음원 선택, A-B 반복, 직접 HTTPS 음원 주소 DownloadManager 저장. YouTube 페이지에서 MP3 추출 기능은 구현하지 않음. 실제 다운로드 테스트 없음.
- Android API 34 에뮬레이터 검증: in_progress/pending
에뮬레이터 실행 중, 잠금/재생/반복 결과 확인 대기.
- 실제 갤럭시 폰/워치 미검증. 다음 작업 시작 시 이 실행의 종료 결과와 로그부터 확인하고, 실패 원인 수정 및 직접 다운로드 테스트 수행. 추가 결제 없음, 공개 GitHub 표준 runner 사용. 테스트 서명이라 이후 버전 교체 설치 호환성 미보장.

## 설치 후 실행 불가 사용자 보고
- 첫 실행 47794980123은 종료 FAIL. 원본 QA artifact 16048872987의 dumpsys에서 `state=PLAYING(3), position=18843` 확인. 기존 정규식은 숫자만 허용하여 실제 재생 상태를 읽지 못함. 동일 로그에서 수정 정규식이 (3,18843) 반환. 마지막 1500줄 logcat FATAL EXCEPTION 0. 에뮬레이터 설치/앱 시작/테스트 음원 재생은 확인되나 사용자 갤럭시 실행 불가 원인은 미확정.
- 테스트 파서 및 launch 로그 보강 커밋 3f9b215863005f16005a41e8c47161d3202aef40. 앱 코드/기존 APK는 수정하지 않음(무근거 변경 금지). 재검증 실행 47795621928: in_progress/pending

- 다음: 재검증 종료 결과 확인; 실제 갤럭시에서 아이콘 클릭 후 종료/오류/화면 무반응 중 어느 상태인지 확인. 실제 기기 로그 없이는 고장 원인 확정 불가. 새 APK는 테스트 서명 차이로 기존 앱에 덮어 설치하지 말 것.

## 재검증 종료 — 2026-12-07
- 실행 47795621928 SUCCESS. 동일 앱 소스, 테스트 파서 수정만. API34: LAUNCH Status ok, 재생 529ms, 화면 OFF 1712→4277ms, 시스템 pause 4429ms 유지, resume 5897ms, stop 6139ms 유지, AB 9991→87ms. 6/6 PASS.
- 사용자는 실제 앱 실행이 아니라 패키지 설치 화면이 닫히는 문제라고 정정. 설치 경로/파일 손상/기존 패키지 서명 충돌/기기 보안 정책 여부 미확정. 기존 서명된 APK를 재확인하고 삼성 내 파일에서 설치 시도하도록 안내. 보안 우회 금지.
