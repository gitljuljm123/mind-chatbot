# Mind Chatbot 개발 원칙

## 작업 범위

- 한국어 자기 탐색과 재미를 위한 대학 프로젝트다. 감정이나 심리테스트 결과로 의료적 판단이나 진단을 내리지 않는다.
- 작업 전에 Git 상태와 기존 파일을 살핀다. `aaa.py`는 수정·삭제하지 않는다. 기존 `.git`과 `.venv`를 유지한다. 커밋과 푸시는 사용자가 직접 한다.
- 요청한 기능을 작은 단위로 구현한다. 회원가입, 관계형 DB, 대형 프레임워크는 도입하지 않는다. 대규모 데이터·모델 다운로드와 비용이 발생하는 외부 API 실행은 기본 개발 및 테스트에 포함하지 않는다.
- PowerShell에서 `.\.venv\Scripts\python.exe`를 사용한다. 필요한 직접 의존성만 `requirements.txt`에 기록하고 Windows x64 및 Python 3.13 호환성을 확인한다.

## 변경 위치

- `backend/main.py`는 앱과 정적 경로, `api/`는 HTTP, `schemas/`는 입력 및 콘텐츠 규격, `services/`는 처리 순서를 담당한다. 경로는 `backend/config.py`에서 프로젝트 루트를 기준으로 계산한다.
- 형태소 분석, 감정 어휘 사전, 감정·주제 분류, 임베딩은 `backend/nlp/` 아래 독립된 구현체로 연결한다. 검색과 출처 처리는 `backend/rag/`, 응답 생성과 프롬프트는 `backend/chatbot/`에 둔다.
- 개발 모드는 키 없이 동작해야 한다. 실제 AI 연동은 명시적으로 선택할 수 있게 분리한다. 수행하지 않은 분석·추천·검색의 결과를 화면이나 API에 꾸며 내지 않는다.
- 서비스명과 인사말은 `APP_NAME`, `APP_GREETING`으로 바꾼다. 공개 설정은 `GET /api/config`에 명시한 값으로 한정한다. UI 색상은 `frontend/css/style.css`의 CSS 변수로 관리한다.
- 심리테스트 문항과 결과는 `data/tests/*.json`에서 관리한다. 같은 유형의 콘텐츠 추가에 코드 수정이 필요 없도록 한다. 새 유형은 스키마·로더·렌더러와 테스트를 함께 확장한다. 프롬프트는 `backend/chatbot/prompts/`에 별도 파일로 둔다.
- 빈 디렉터리는 `.gitkeep`으로 Git에 남긴다. 텍스트 파일은 UTF-8로 작성한다.

## 데이터 보호

- 사용자 발화와 응답을 파일, 로그, DB, 브라우저 영구 저장소에 남기지 않는다. `data/conversations/`에는 사용 권한과 비식별 처리를 확인한 예시 자료만 둔다.
- API 키는 백엔드 환경변수에만 둔다. 실제 키를 `.env.example`, 응답, 로그, 테스트 데이터, 정적 파일이나 Git에 넣지 않는다.
- 프론트엔드는 Vanilla JavaScript를 사용한다. 사용자 입력과 챗봇 응답은 `textContent`로 표시한다. 한글 조합 중 Enter와 새 대화 이후 이전 요청이 돌아오는 경우를 고려한다.

## 검증

- 변경 후 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`를 실행한다. 의존성을 바꿨다면 `.\.venv\Scripts\python.exe -m pip check`도 확인한다.
- UI 변경은 로컬 서버에서 좁은 화면과 넓은 화면, 버튼 전송, Enter·Shift+Enter, 초기화와 오류 복구를 확인한다.
- 실행 방법과 API, 구현 범위가 달라지면 `README.md`와 필요한 테스트를 갱신한다. 완료 보고에서는 직접 검증한 항목과 미구현 항목을 구분한다.
