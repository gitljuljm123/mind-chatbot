# 마음의 언어

한국어 대화와 심리테스트를 통해 일상을 돌아보는 인공지능 언어학 기말 프로젝트입니다. 흰색과 녹색을 사용한 로컬 웹 앱으로, 일반 대화와 심리테스트를 비슷한 비중으로 구성했습니다. 재미와 자기 탐색을 위한 활동이며 의료 상담이나 진단을 제공하지 않습니다.

**2차 개발 범위**는 채팅 안에서 진행하는 JSON 기반 테스트입니다. 일반 대화는 API 키 없이 고정된 두 문장으로 답하는 개발 모드입니다. 실제 AI 호출, 모델 다운로드, 감정·주제 분석, RAG 검색과 개인화 추천은 실행하지 않습니다.

## Windows에서 실행하기

프로젝트 루트의 PowerShell에서 실행하세요. 기존 Windows x64, Python 3.13.3 가상환경을 사용합니다.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

브라우저에서 [마음의 언어](http://127.0.0.1:8000/)를 여세요. 종료할 때는 터미널에서 Ctrl+C를 누르세요. 다른 포트를 쓰면 주소도 함께 바꿔 주세요.

새로 복제한 환경에서 필요한 경우에만 가상환경과 패키지를 준비합니다. 직접 의존성은 FastAPI, Uvicorn, Pydantic, python-dotenv 네 가지입니다.

```powershell
if (-not (Test-Path -LiteralPath .venv)) { py -3.13 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

## 화면 사용법

1. 대화 예시를 누르거나 직접 입력합니다. 버튼 또는 Enter로 전송하고 Shift+Enter로 줄을 바꿉니다. 한글을 조합하는 중에는 Enter로 전송하지 않습니다.
2. 왼쪽 목록에서 카테고리를 고르거나 첫 화면의 바로 시작 카드를 누릅니다. 모바일에서는 왼쪽 위 메뉴나 **전체 보기**로 목록을 엽니다. 바로 시작에는 파일명 순서상 처음 세 개가 표시됩니다.
3. 소개와 안내를 읽고 **시작하기**를 누릅니다. 문항은 한 번에 한 개씩 표시됩니다. 버튼, 번호, 문구 또는 별칭을 사용할 수 있습니다. 예를 들어 첫 테스트에서 `1`, `1번`, `산책`, `저는 산책을 선택할게요`는 모두 같은 선택입니다. 선택이 모호하면 문항을 유지하고 다시 묻습니다.
4. 감정 카드는 원하는 수만큼 골라 **선택 완료**를 누르거나 `1, 3`처럼 입력합니다. 자유 응답은 문장으로 적습니다. **이전 문항**을 누르면 답변을 수정할 수 있습니다. 최종 답변 제출과 동시에 결과가 나오며, 그 뒤에는 다시 검사할 수 있습니다.
5. **일시 정지**를 누르면 일반 대화로 전환됩니다. **이어 하기**를 누르면 작성 중인 답변도 돌아옵니다. **중단**하면 해당 진행을 끝내고 처음부터 다시 시작할 수 있습니다. 한 번에 하나의 테스트만 열 수 있습니다.
6. 결과 카드의 답변 요약, 해석과 관련 테스트를 확인합니다. 카드 아래 후속 질문부터 일반 대화로 돌아갑니다. 관련 테스트는 JSON에 작성한 연결입니다. 같은 테스트를 다시 완료해도 목록의 완료 개수에는 한 번만 포함됩니다.

대화, 답변 초안, 결과 및 완료 표시는 현재 페이지 메모리에만 남습니다. **새 대화** 또는 새로고침으로 지워집니다. 서버는 콘텐츠만 캐시합니다. 회원가입, DB, 대화 파일, 브라우저 영구 저장소를 사용하지 않습니다.

## 예제와 콘텐츠 추가

다섯 예제는 **시스템 동작 검증용 임시 콘텐츠**입니다. 검증된 심리검사나 최종 제출용 문항으로 사용하지 마세요. 풍경 SVG도 외부 다운로드 없이 만든 로컬 임시 이미지입니다.

| 테스트 | 유형 | 카테고리 | JSON 파일 |
| --- | --- | --- | --- |
| 나에게 한 시간이 생긴다면 | `single_choice` | 성격 | [free_hour.json](data/tests/free_hour.json) |
| 마음에 드는 풍경 고르기 | `image_choice` | 자아 탐색 | [landscape.json](data/tests/landscape.json) |
| 일상 속 휴식 습관 | `score` | 자아 탐색 | [rest_habits.json](data/tests/rest_habits.json) |
| 오늘의 마음 카드 | `emotion_card` | 감정 | [today_cards.json](data/tests/today_cards.json) |
| 숲속에서 발견한 집 | `free_text` | 상상·재미 | [woodland_house.json](data/tests/woodland_house.json) |

인간관계, 가치관, 연애를 포함한 7개 분류를 지원합니다. 해당하는 예제가 없으면 목록에서 빈 상태를 안내합니다. 같은 유형은 JSON 하나를 추가하면 됩니다. 기존 `free_hour.json`은 ID를 유지하고 버전 2로 이관했습니다. [테스트 JSON 작성 안내](docs/test-json.md)에 필드별 규칙, 버전 1 이관, 유효한 예시와 검증 절차가 있습니다.

## 설정과 화면 교체

기본 실행에는 `.env`가 필요 없습니다. 이름이나 첫 인사를 바꾸려면 다음 명령으로 예시 파일을 복사하고 UTF-8로 편집한 뒤 서버를 다시 시작하세요. 기존 환경변수가 파일보다 우선합니다.

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

- `APP_NAME`은 서비스명, 탭, FastAPI 제목에 반영됩니다. `APP_GREETING`은 첫 인사와 첫 말풍선에 쓰입니다. 큰따옴표 안에서 `\n`으로 제목과 다음 줄을 나눕니다.
- `OPENAI_API_KEY`는 비워 두세요. 실제 키를 프론트엔드, Git, 예시 파일에 넣지 마세요.
- 색상은 `frontend/css/style.css`의 `:root`에 있습니다. 로고와 말풍선 아이콘은 `frontend/assets/icons/mark.svg`, 임시 캐릭터는 `frontend/assets/images/sprout.svg`입니다. 같은 경로의 파일을 교체하면 됩니다. 고양이 캐릭터와 오른쪽 언어 분석 패널은 추후 작업입니다. 패널은 `body` 그리드에서 `main` 뒤에 열을 추가해 연결할 수 있습니다.

## HTTP API

`backend/main.py`가 화면과 API를 같은 주소에서 제공합니다. 정적 파일은 `frontend/`만 공개합니다.

| 요청 | 동작 |
| --- | --- |
| `GET /`, `GET /static/…` | 채팅 화면 및 정적 파일 |
| `GET /api/health` | `{"status":"ok"}` |
| `GET /api/config` | 공개 설정 `name`, `greeting`, `message_limit` |
| `POST /api/chat` | `{"message":"안녕하세요"}`를 받아 `reply`, `mode` 반환 |
| `GET /api/tests` | `categories`, 소개와 문항을 담은 `tests` 반환. 배점과 결과 매핑은 제외 |
| `POST /api/tests/{test_id}/answer` | 이전 답변과 현재 답변 검증, 선택 인식, 마지막 문항에서 결과 계산 |

일반 대화와 테스트 문장은 앞뒤 공백을 제외한 1~2,000자입니다. 일반 대화의 `mode`는 `development`입니다. 번호는 1부터 시작합니다. `numbers`와 `text` 중 하나만 보냅니다. 점수형 두 번째 문항의 요청 예시입니다.

```json
{
  "previous": [{"question_id": "break", "numbers": [1]}],
  "answer": {"question_id": "space", "text": "네"}
}
```

첫 문항은 `previous`를 생략해도 됩니다. 응답의 `answer`는 서버가 확인한 답이고 `display`는 말풍선 문구입니다. 다음 문항에서 앞선 `answer`를 순서대로 `previous`에 넣습니다. 진행 중에는 `result`가 `null`입니다. 마지막에는 `sections`, `summary`, `score`, `follow_up`, `related_ids`가 포함됩니다. 점수형 이외의 `score`는 `null`입니다.

서버는 요청마다 앞선 답변까지 다시 검증합니다. 수정 시 해당 문항 앞까지의 답만 전달합니다. 서버에 개인별 누적 점수나 결과를 저장하지 않으므로 서로 다른 창의 기록이 섞이지 않습니다. 화면에서 전송 중 입력과 이미 응답한 카드의 재사용을 막습니다. 같은 유효한 HTTP 요청을 직접 다시 보내면 서버는 같은 규칙으로 독립 계산합니다.

잘못된 입력, 문항 순서, 중복 번호, 임의 점수나 결과 ID는 HTTP 422, 없는 테스트는 404입니다. 콘텐츠 로딩 오류는 503이며 일반 채팅은 계속 사용할 수 있습니다.

## 자동 검증

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

Python 테스트는 임시 로컬 서버로 API와 정적 경로를 검증하고, 콘텐츠 오류, 선택 인식, 다섯 유형의 결과, 점수 경계와 사용자 간 분리를 확인합니다.

브라우저 검증은 선택 사항입니다. Windows에 Chrome과 Node.js 22가 있으면 서버가 실행되는 동안 별도 PowerShell에서 아래 명령을 실행합니다. 다른 포트를 사용한다면 숫자를 바꾸세요. Chrome 경로가 다르면 `CHROME_PATH` 환경변수로 실행 파일을 지정합니다.

```powershell
node tests/browser.mjs 8000
```

별도의 임시 프로필에서 데스크톱과 모바일 크기로 전송, 키 입력, 오류 복구, 테스트 시작·수정·중단·이어 하기, 중복 클릭, 결과, 초기화를 확인합니다. 앱 실행 자체에는 Node.js가 필요 없습니다.

## 구현 위치와 다음 단계

| 위치 | 역할 |
| --- | --- |
| `backend/config.py`, `backend/api/` | 프로젝트 경로와 환경 설정, HTTP 진입점 |
| `backend/schemas/psychology_test.py`, `test_answer.py` | 콘텐츠 및 답변 규격 |
| `backend/services/test_catalog.py`, `test_progress.py`, `test_results.py` | 콘텐츠 로딩, 답변 순서와 검증, 결과 계산 |
| `frontend/js/chat.js`, `test-session.js`, `cards.js` | 채팅과 요청 제어, 현재 진행 기록, 카드 렌더링 |
| `backend/nlp/choice_matching.py` | 번호와 선택지 문구·별칭 인식. 형태소 기반 인식으로 확장할 위치 |
| `backend/nlp/morphology.py`, `classification.py`, `embeddings.py` | 형태소, 감정·주제, 문장 임베딩을 위한 인터페이스 |
| `backend/rag/retrieval.py` | 허가된 자료 검색과 출처 처리 인터페이스 |
| `backend/services/chat.py`, `backend/chatbot/` | 현재 개발 응답과 향후 생성 모델 연결. 프롬프트는 `prompts/`에 별도 관리 |

개인화 기능을 도입할 때는 `calculate_result()`가 만든 기본 결과를 유지하고, `submit_answer()` 이후 서비스에서 현재 세션의 필요한 문맥과 함께 별도 설명을 생성할 수 있습니다. 지금은 일반 대화 이력을 테스트 API에 보내지 않습니다. 자유 응답은 입력한 문장을 그대로 모아 보여 주고 미리 작성한 후속 질문만 제공합니다. 순위형은 지원하지 않습니다.
