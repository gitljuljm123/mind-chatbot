# 마음의 언어 8차 인수인계

2026-12-15 · 기준 커밋 `419d427` · Windows x64, Python 3.13.3, Node.js 22, Chrome

## 실행

[개발 화면](http://127.0.0.1:8003/)에서 확인하세요. 기존 8001과 8003 서버를 유지했습니다. 이전 화면이 보이면 현재 대화가 지워져도 괜찮을 때 Ctrl+F5를 누르세요. 8003이 꺼져 있으면 프로젝트 루트 PowerShell에서 실행합니다.

```powershell
$env:CHAT_MODE = 'development'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8003 --no-access-log
```

## 화면과 변경 파일

- `frontend/index.html`에 부제 ‘대화로 알아가는 나의 마음’, 마음이, 서비스명, 질문과 보조 문구, 시작 버튼 3개, 기록 및 비진단 안내를 적용했습니다. 서비스명은 기존 공개 설정에서 읽습니다. 첫 화면 문구는 HTML에서, 대화를 열 때 첫 말풍선은 기존 `APP_GREETING`에서 가져옵니다.
- `frontend/css/style.css`의 색상 변수와 반응형 규칙으로 흰색 채팅 영역, 연녹색 사이드바, 아이보리 배경, 테스트 카드와 분석 패널을 구성했습니다. 주제·추천은 연한 녹색으로 묶고 자료마다 출처를 펼쳐 볼 수 있게 정리했습니다. 기존 감정·표현별 색 구분을 유지했습니다.
- `frontend/assets/images/mascot.png`는 원본 2048×2048 파일을 그대로 공유합니다. 첫 화면은 150~180px, 챗봇 프로필은 44px, 좁은 화면에서는 40px입니다. 얼굴 위치는 CSS의 `.assistant::before, .waiting::before`에서 조정합니다. 기존 사이드바 로고와 로컬 풍경 이미지를 유지했습니다. 외부 글꼴이나 이미지를 받지 않았습니다.
- `frontend/js/chat.js`에서 기분·고민 버튼은 기존 메시지 전송에 연결했습니다. 테스트 버튼은 넓은 화면에서 바로 시작 목록을 전체로 확장하고 850px 이하에서는 기존 목록을 엽니다. 테스트를 고르면 소개 카드로 전환합니다. 선택만으로 AI 요청을 보내지 않습니다. 응답 대기 중 점 3개를 보여 주고 응답·실패·중단 시 제거합니다.
- `tests/browser.mjs`에 마스코트 로드와 크기, 시작 버튼, 얼굴 프로필, 대기 표시와 초기화 검사를 추가했습니다. [README](../README.md)에 사용법과 캐릭터 위치를 갱신했습니다.

## 검증 결과

개발 모드에서 다음 명령을 실행했습니다. 브라우저 검사는 8003 서버가 실행 중일 때 별도 터미널에서 진행합니다.

```powershell
$env:CHAT_MODE = 'development'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Get-ChildItem -LiteralPath frontend/js -Filter *.js | ForEach-Object { node --check $_.FullName }
node --check tests/browser.mjs
node tests/browser.mjs 8003 --require-model --require-e5
git diff --check
```

- Python 94개 모두 통과, 30.926초. JavaScript 6개 파일 문법 검사 통과. Chrome 검사에서 처리되지 않은 JavaScript 예외가 없었습니다.
- 1440×900, 1024×768, 390×844, 320×640에서 화면 너비와 초기 상태를 검사했습니다. 첫 화면, 채팅 프로필, 추천 카드와 검색 자료를 열어 실제 표시도 확인했습니다. 모바일은 Chrome 화면 크기 에뮬레이션입니다.
- 버튼·Enter·Shift+Enter·한글 조합, 전송 잠금과 오류 복구, 새 대화·새로고침, 늦은 응답 무시, 테스트 5종과 수정·중단·재시작·일시 정지·복귀·중복 제출 방지를 확인했습니다.
- 실제 로컬 KOTE와 E5를 연결해 감정 분석, 추천과 거절, 이전 메시지 분석, 검색 ID·점수·출처 링크를 확인했습니다. 모의 AI로 유료 선택, 사용량·예상 비용, 문맥과 초기화를 검증했습니다. 8차 실제 유료 호출은 0회입니다.

## 9차 참고사항

백엔드, API 계약, 분석 및 추천 알고리즘, 테스트 진행·결과 계산, 모델과 데이터는 변경하지 않았습니다. 기존 예제 5개를 유지했습니다. [7차 인수인계](phase7-handoff.md)의 AI 전송 범위와 비용 제한을 참고하세요.

최종 콘텐츠를 적용할 때는 `content_pending/tests/`와 [설계](TEST_DESIGN.md)·[출처](TEST_SOURCES.md)를 먼저 대조하세요. 문항 규격, 점수 경계, 관련 ID, 동물 이미지 경로, 추천 결과와 현재 예제 ID를 사용하는 브라우저 검사를 함께 확인해야 합니다. 현재 바로 시작 목록은 처음 세 개를 표시합니다. 실물 모바일의 가상 키보드와 긴 제목·선택지의 줄바꿈은 추가 확인 대상입니다.
