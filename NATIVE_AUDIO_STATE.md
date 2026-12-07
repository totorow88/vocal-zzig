# Native Android audio — 2026-12-07
- 원본 웹앱 변경 없음. 독립 브랜치 qa/android-native-audio-20261207.
- APK 빌드 커밋 126eee16004728f056d607d079e30259dbd2ad79, 실행 https://github.com/totorow88/vocal-zzig/actions/runs/47794980123
- 빌드 및 apksigner 검증 통과. ZIP artifact 16047314094, APK SHA256 eca96e2ebace93b3a237e8840e2b5e6f3a5921b10fabb8a0541bc9772313902a. artifact에서 추출한 APK ZIP 무결성 및 SHA 일치 확인.
- Android MediaPlayer foregroundServiceType mediaPlayback, partial wake lock, MediaSession, 로컬 SAF 음원 선택, A-B 반복, 직접 HTTPS 음원 주소 DownloadManager 저장. YouTube 페이지에서 MP3 추출 기능은 구현하지 않음. 실제 다운로드 테스트 없음.
- Android API 34 에뮬레이터 검증: in_progress/pending
에뮬레이터 실행 중, 잠금/재생/반복 결과 확인 대기.
- 실제 갤럭시 폰/워치 미검증. 다음 작업 시작 시 이 실행의 종료 결과와 로그부터 확인하고, 실패 원인 수정 및 직접 다운로드 테스트 수행. 추가 결제 없음, 공개 GitHub 표준 runner 사용. 테스트 서명이라 이후 버전 교체 설치 호환성 미보장.
