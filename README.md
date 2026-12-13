# Mind Chatbot

한국어 대화를 바탕으로 자신을 돌아보는 인공지능 언어학 기말 프로젝트입니다. 자기 탐색과 재미를 위한 서비스이며 의료 상담이나 정신질환 진단을 제공하지 않습니다.

현재는 **개발 모드**만 동작합니다. 어떤 메시지에도 같은 임시 답변을 보냅니다. API 키가 있어도 외부 AI를 호출하지 않으며, 모델과 학습 데이터를 내려받지 않습니다.

## Windows에서 시작하기

VS Code에서 프로젝트 루트를 열고 PowerShell 터미널을 사용하세요. 이 프로젝트의 기존 `.venv`는 Python 3.13.3 64비트입니다. 아래 명령은 해당 인터프리터를 직접 사용하므로 별도의 활성화나 실행 정책 변경이 필요 없습니다.

### 설치 및 실행

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

브라우저에서 [채팅 화면](http://127.0.0.1:8000/)을 여세요. 서버를 종료하려면 터미널에서 Ctrl+C를 누르세요. 포트를 바꿀 때는 접속 주소의 포트도 맞춰 주세요.

새로 복제한 폴더에 가상환경이 없는 경우에만 아래 명령으로 만든 뒤 설치하세요.

```powershell
if (-not (Test-Path -LiteralPath .venv)) { py -3.13 -m venv .venv }
```

### 설정 바꾸기

기본값으로 실행할 때는 `.env`가 필요 없습니다. 이름이나 인사말을 바꿀 때만 아래 명령으로 예시를 복사하고 `.env`를 UTF-8로 편집한 뒤 서버를 다시 시작하세요. PowerShell에 이미 설정된 환경변수가 파일보다 우선합니다.

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

| 설정 | 적용 위치 |
| --- | --- |
| `APP_NAME` | 브라우저 탭, 상단 서비스 이름, FastAPI 제목 |
| `APP_GREETING` | 첫 화면 제목, 새 채팅의 첫 메시지 |
| `OPENAI_API_KEY` | 향후 백엔드 연동용입니다. 지금은 비워 두세요. |

실제 키는 `.env.example`, 프론트엔드, Git에 넣지 마세요. 기본값은 `backend/config.py`, 색상은 `frontend/css/style.css`의 `:root`, 시작 문구는 `frontend/index.html`에 있습니다.

## 현재 가능한 작업

- 시작 문구를 누르거나 메시지를 입력하고 전송 버튼 또는 Enter를 사용합니다. Shift+Enter로 줄을 바꿉니다.
- 사용자와 챗봇 메시지를 구분해 표시합니다. 채팅은 현재 페이지에만 유지합니다. 새로고침하거나 **새 대화**를 누르면 화면의 대화가 사라집니다. 서버는 대화 이력을 저장하지 않습니다.
- 새 대화를 시작하면 진행 중인 전송을 취소합니다. 전송 실패 시 입력을 복원합니다.
- JSON 형식의 상황 선택형 예시를 읽고 검증할 수 있습니다. 채팅 화면에서 테스트를 진행하는 기능은 아직 없습니다.

## HTTP API

FastAPI가 화면과 API를 한 주소에서 제공합니다. 브라우저에 공개하는 정적 파일의 범위는 `frontend/`입니다.

| 요청 | 동작 |
| --- | --- |
| `GET /` | 채팅 화면 |
| `GET /static/…` | CSS, JavaScript, SVG 파일 |
| `GET /api/health` | `{"status":"ok"}` |
| `GET /api/config` | 공개 설정 `name`, `greeting`, `message_limit` |
| `POST /api/chat` | `{"message":"안녕하세요"}`를 받아 `reply`와 `mode`를 반환 |

채팅에는 앞뒤 공백을 제외한 1~2,000자 문자열만 보낼 수 있습니다. 필드 누락·추가, 공백뿐인 메시지, 잘못된 자료형, 길이 초과에는 HTTP 422를 반환합니다. 현재 응답의 `mode`는 항상 `development`입니다.

서버 실행 중 다른 PowerShell 탭에서 확인할 수 있습니다.

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/health
$body = @{ message = '오늘 산책을 했어요.' } | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/chat -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
```

## 파일 구조

```text
newPr/
├── backend/
│   ├── __init__.py
│   ├── main.py                      FastAPI 앱과 정적 파일 제공
│   ├── config.py                    경로와 환경변수
│   ├── api/                         __init__.py, routes.py
│   ├── chatbot/
│   │   ├── __init__.py
│   │   ├── development.py           로컬 임시 답변
│   │   └── prompts/system.txt       향후 사용할 프롬프트 초안
│   ├── nlp/                         __init__.py, morphology.py, classification.py, embeddings.py
│   ├── rag/                         __init__.py, retrieval.py
│   ├── schemas/                     __init__.py, chat.py, psychology_test.py
│   └── services/                    __init__.py, chat.py, test_catalog.py
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   ├── js/chat.js
│   └── assets/
│       ├── icons/mark.svg
│       └── images/sprout.svg
├── data/
│   ├── emotions/                    감정 어휘 사전
│   ├── psychology/                  심리학 자료
│   ├── conversations/               활용 허가를 받은 대화 예시
│   ├── tests/free_hour.json         상황 선택형 예시 1개
│   └── training/                    학습용 데이터
├── models/                          향후 학습한 모델
├── scripts/                         전처리 및 학습 스크립트
├── tests/                           test_api.py, test_catalog.py
├── .env.example
├── .gitignore
├── aaa.py                           기존 파일, 앱 실행과 무관
├── requirements.txt
├── README.md
└── AGENTS.md
```

빈 폴더는 `.gitkeep`으로 유지합니다. 로컬 환경의 `.git/`, `.venv/`, `.env`, 캐시 파일은 위 목록에서 생략했습니다.

## 테스트 콘텐츠 추가하기

1. `data/tests/free_hour.json`을 같은 폴더에 새 이름으로 복사하세요. 파일 하나가 테스트 하나입니다.
2. `id`를 다른 테스트와 겹치지 않게 바꾸고 `title`, `question`을 작성하세요. 현재 `schema_version`은 `1`, `type`은 `situation`입니다.
3. `choices`에 선택지 두 개 이상을 넣으세요. 각 선택지의 `text`는 표시 문구이며 `result_id`는 `results` 안의 키입니다. 모든 결과는 한 번 이상 참조해야 하며 `title`과 `description`을 갖습니다.
4. 아래 자동 테스트로 형식, 결과 연결, ID 중복을 검사하세요. 동일한 유형은 JSON만 추가하면 `backend.services.test_catalog.load_tests()`가 읽어 들입니다.

현재 형식은 한 문항에서 하나를 선택하는 방식입니다. 새 유형이나 여러 문항의 점수 합산이 필요해지면 스키마, 로더, 화면의 진행 로직을 함께 확장하세요.

## 자동 테스트

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

API 테스트가 임시 로컬 포트로 Uvicorn을 열고 종료합니다. 별도 서버나 API 키가 필요 없습니다. 정적 파일, 비공개 경로, 입력 검증, 개발 응답과 JSON 콘텐츠를 확인합니다.

## 미구현 기능과 확장 위치

| 예정 기능 | 시작할 파일 |
| --- | --- |
| 형태소 분석, 감정 사전, TF-IDF + SVM 감정·주제 분류 | `backend/nlp/morphology.py`, `classification.py` |
| 문장 임베딩과 코사인 유사도 기반 추천 | `backend/nlp/embeddings.py`, `backend/services/` |
| 대화 예시와 심리학 자료 검색, RAG 답변 | `backend/rag/retrieval.py` |
| OpenAI 일반 대화 및 결과 기반 후속 대화 | `backend/services/chat.py`, `backend/chatbot/` |
| 채팅 안에서 테스트 선택·진행, 결과 카드, NLP 패널 | `backend/schemas/psychology_test.py`, `frontend/js/` |
| 그림·상황·순위·감정 카드·자유 응답 유형 | `data/tests/`, `backend/services/test_catalog.py` 및 유형별 화면 |

NLP와 RAG 파일은 구현체를 연결할 수 있는 Python `Protocol`과 데이터 형식을 정의합니다. 현재 채팅 경로는 이를 호출하지 않습니다. 첫 확장으로 상황형 JSON을 채팅에서 선택하고 결과를 확인하는 흐름을 권장합니다.

## Python 3.13 호환 범위

직접 의존성은 FastAPI, Uvicorn, Pydantic, python-dotenv 네 가지입니다. Windows x64의 기존 Python 3.13.3 가상환경에서 `requirements.txt` 버전으로 설치와 테스트를 확인했습니다.

추후 사용할 [kiwipiepy](https://pypi.org/project/kiwipiepy/#files), [scikit-learn](https://pypi.org/project/scikit-learn/#files), [NumPy](https://pypi.org/project/numpy/#files), [pandas](https://pypi.org/project/pandas/#files)는 이 환경에 맞는 Windows용 배포 파일을 확인했습니다. [OpenAI SDK](https://pypi.org/project/openai/)와 임베딩 구현 후보인 [Sentence Transformers](https://pypi.org/project/sentence-transformers/)는 배포 정보에 Python 3.13이 명시되어 있습니다. 이들 패키지의 설치, 상호 의존성, 모델 실행 검증은 실제 기능을 추가할 때 진행합니다.
