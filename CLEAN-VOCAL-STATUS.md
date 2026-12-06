# Clean Vocal V1 — 작업 상태 (2026-12-06)

- 기존 Vercel 및 main 소스 수정 없음. 독립 신규 구현: clean-vocal-v1/index.html.
- 테스트 브랜치: clean-vocal-qa-v1.
- 초기 브라우저 검사 실패: run 47615210788 (Ubuntu 26.04 / Playwright 1.55.0 미지원). Ubuntu 24.04 고정 후 run 47615265414에서 10/10 통과.
- 최종 릴리스 게이트 실행: https://github.com/totorow88/vocal-zzig/actions/runs/47615602612
- 검증 커밋: 488d7b97676bd057ebe9c0eebb0b97a9752c0426
- 앱 SHA-256: 283ca5f00cbfc14291b80e6929d93c97edea0ac36a741d3d7bbb86da5fd11848
- 실제 브라우저 기능 10/10. 오디오 8초, 재생 시계 1.262388초, 반복 후 1초, 일시정지 1.01956초 유지, 반복 OFF 종료 1.62734초, 정지 1초, 새로고침 저장 구간 2–4초 복원, 모의 마이크 녹음 5890 bytes 및 재생 0.112411초, JS 오류 0.
- 릴리스 검사 6개 부정 대조군 모두 거부: 다른 커밋, 누락 테스트, FAIL, BLOCKED, 근거 null, 소스 변경. 검증된 ZIP 생성 및 내용/해시 확인.
- 상태: VERIFIED_LOCAL_AUDIO_SCOPE. 실제 유튜브 재생, 물리 마이크, 실물 모바일 호환, 가수 피치/가사 싱크 미검증. 실제 음원 파일 불러오기 별도 미검증. 앱 기능 전부 완료라고 판정하지 않음.
- 공개 배포: 미실행. 저장소 Pages has_pages=false 확인. 기존 연결은 Pages 설정 쓰기 기능이 없음. 비용 확정 불가한 Render 신규 자원도 생성하지 않음.
- 다음: 사용자가 GitHub Settings > Pages > Source: GitHub Actions 활성화하고 Settings > Secrets and variables > Actions > Variables에 CLEAN_VOCAL_V1_ENABLE_PAGES=true 설정(기존 Pages가 다른 사이트에 사용 중이면 진행 금지). 이후 새 커밋 시 browser→release→publish. github-pages 환경이 해당 브랜치 배포를 허용해야 함. HTTPS에서 실제 배포 후 회귀 검사 및 사용자 실기기 검증.
- 무료 공개 저장소 표준 GitHub-hosted runner 이용. 공개 저장소에 개인 파일/비밀값/녹음 금지.
- 향후 기능 하나씩 추가: 각 변경은 QA 브랜치에서 검증; 실패/미검증은 기록; 정상 커밋과 테스트 이력 보존. Pages 게시 전 단계에서 실패하면 배포 job 실행되지 않음.

## V1.1 candidate
- Previous verified release: 488d7b97676bd057ebe9c0eebb0b97a9752c0426 (do not overwrite).
- Woody selected by default; explicit connect; fix zero metadata, reconnect and observable actual progress; 10 baseline tests, 7 mock tests and real external YouTube test required for release. Real YouTube failure blocks release. No Vercel.
- Status: BLOCKED_REAL_YOUTUBE. Local tests 10/10 and mocked YouTube 7/7 passed; actual external video time stayed 0.00 and original watch page displayed sign-in anti-bot challenge. Release and publish jobs SKIPPED. No Vercel or production changes.
- Current candidate: c06d148c9959fa485fe154d71999c048a714a025
- Run: https://github.com/totorow88/vocal-zzig/actions/runs/47616361031
- Evidence: qa-history/20261206-woody-v1.1.json (permanent repository record, not expiring artifact).
- Next: legitimate normal user-browser YouTube test; no login/bot bypass. Physical-device microphone and complete UI still unverified. Existing public repo must not be used for an unrestricted Windows self-hosted runner. GitHub Pages needs initial activation, and publication remains gated.
