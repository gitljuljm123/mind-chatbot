# 마음의 언어 3차 개발 인수인계

2026년 12월 14일 기준. 인공지능 언어학 기말 프로젝트의 2차 버전(`918f663`)에 로컬 한국어 분석과 오른쪽 패널을 추가했습니다. 3차 작업은 커밋·푸시하지 않았습니다. 프로젝트의 [개발 원칙](../AGENTS.md), [실행 설명](../README.md), [테스트 콘텐츠 규격](test-json.md)을 함께 확인하세요. [2차 기록](phase2-handoff.md)은 당시 상태를 설명합니다.

## 이 PC에서 바로 확인하기

검증 당시 8000번 포트에 기존 서버가 있어 3차 버전은 [http://127.0.0.1:8001/](http://127.0.0.1:8001/)에서 실행했습니다. 화면이 같아도 이전 서버에서는 분석 API를 사용할 수 없습니다. [API 목록](http://127.0.0.1:8001/docs)에 `POST /api/analyze`가 있는지 확인하세요.

서버가 꺼져 있으면 프로젝트 루트의 PowerShell에서 실행하세요. 이 PC에는 필요한 의존성이 설치되어 있습니다.

```powershell
Set-Location -LiteralPath 'C:\Users\ljulj\OneDrive\바탕 화면\newPr'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001 --no-access-log
```

다른 설치 환경이나 2차 버전의 가상환경에서는 실행 전에 `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`를 한 번 실행합니다. 포트를 바꿀 때는 접속 주소와 브라우저 검증 명령도 맞추세요.

### 화면에서 시험하는 순서

1. 기본 화면에서 오른쪽 위 **언어 분석**을 누릅니다. 처음에는 분석할 문장을 보내라는 안내가 나옵니다. 다시 누르거나 닫기 버튼을 누르면 닫힙니다.
2. 일반 대화에서 `요즘 취업 준비가 너무 힘들어요.`를 전송합니다. 첫 요청은 Kiwi를 준비하므로 몇 초 걸릴 수 있습니다. 고정된 개발 답변과 별개로 오른쪽 패널에 실제 언어 분석이 표시됩니다.
3. **요즘**과 **너무**의 표시를 확인하고 강조 항목을 펼칩니다. **너무 → 힘들다**와 관련 형태소가 나옵니다. 표에서 `힘들/VA`의 한국어 품사명, 기본형과 위치를 확인합니다.
4. `기쁘지만 조금 불안해요.`를 보내고 대조·완화를 확인합니다. 첫 말풍선 옆 파형 버튼 또는 패널의 메시지 목록으로 이전 분석을 다시 봅니다. 같은 문장을 한 번 더 보내도 기존 분석을 재사용합니다.
5. **나에게 한 시간이 생긴다면**을 시작합니다. `산책하고 싶지 않아요`는 선택을 다시 확인하고, `산책보다는 집에서 쉬고 싶어요`는 휴식으로 연결됩니다. 버튼·번호와 선택형 답변은 이전 문장 분석을 덮어쓰지 않습니다.
6. **숲속에서 발견한 집**에서 한 문장을 직접 입력합니다. 현재 답의 분석이 표시됩니다. 이전 문항으로 돌아가면 해당 말풍선과 분석이 목록에서 빠집니다. 다시 제출한 답으로 새 결과를 확인하세요. 최종 결과 카드는 기존의 문장 모음과 공통 후속 질문을 유지합니다.
7. **새 대화** 또는 새로고침으로 기록과 패널을 초기화합니다. 폭이 1,024px 이상이면 세 영역이 함께 표시되고, 더 좁은 화면에서는 분석 패널이 위에 열립니다. 닫기 버튼, 바깥 영역 또는 Esc로 복귀합니다.

## 실제 설치 환경과 성능

- Windows AMD64, Python 3.13.3, 기존 `.venv`에서 설치·실행했습니다. 기존 FastAPI, Uvicorn, Pydantic, python-dotenv는 유지했습니다.
- 직접 추가한 의존성은 `kiwipiepy==0.25.1`입니다. 필수 하위 패키지는 `kiwipiepy_model 0.25.0`, `numpy 2.5.5`, `tqdm 4.70.1`, `colorama 0.4.6`입니다. 별도의 감정 데이터셋, 임베딩 모델, 외부 AI API는 사용하지 않았습니다.
- 새 Python 프로세스에서 모듈을 가져온 뒤 `perf_counter()`로 측정했습니다. Kiwi 인스턴스 생성과 첫 문장 분석을 합쳐 약 **3.18초**였습니다. 아래 예문 10개를 한 번씩 준비한 뒤 20회씩 총 200번 `analyze_text()`를 실행한 결과 중앙값 **0.61ms**, 평균 **0.58ms**, 95백분위 **0.82ms**였습니다. HTTP, JSON 직렬화, 브라우저 렌더링은 제외했습니다. 기기와 문장 길이, 초기 파일 캐시 상태에 따라 달라집니다.

## 처리 순서와 파일

| 위치 | 구현 내용 |
| --- | --- |
| `backend/config.py`, `requirements.txt` | 프로젝트 기준 자료 경로, 직접 의존성 버전 |
| `backend/nlp/morphology.py` | 프로세스 내 Kiwi 한 개를 지연 초기화하고 잠금으로 공유. `split_into_sents(return_tokens=True)` 한 번으로 문장과 토큰 획득 |
| `backend/nlp/keywords.py` | 명사·고유 명사·용언·부사 및 일부 보조 용언 선별. 파생 접미사를 결합하고 순서를 유지해 중복 제거 |
| `backend/nlp/expressions.py` | 문장 내부 형태소·품사 패턴 비교. 긴 패턴을 먼저 적용하고 인접한 용언만 대상 후보로 반환 |
| `backend/nlp/choice_matching.py` | 번호·문구·별칭이 명확하면 바로 처리. 그 밖의 단일 선택은 부정 여부와 희망·선택 표현을 확인하고 남은 동작 전체를 비교 |
| `backend/services/language_analysis.py` | 토큰을 키워드와 표현 분석에 재사용. 미연결 모듈의 상태 관리 |
| `backend/schemas/language.py`, `chat.py`, `test_answer.py` | 독립 분석 입력, 결과와 선택적 분석 포함 응답 형식 |
| `backend/api/routes.py`, `backend/api/psychology_tests.py` | 독립 분석, 채팅 및 현재 자유 응답에 분석 제공. 기존 기본 응답 유지 |
| `frontend/index.html`, `frontend/css/style.css` | 패널, 파형 버튼, 작은 화면 전환 및 긴 결과의 스크롤 |
| `frontend/js/chat.js`, `frontend/js/analysis.js` | 전송과 분석 결과 연결, 이전 메시지 선택, 원문 표시, 동일 문장 재사용과 초기화 |
| `tests/test_language.py`, `tests/test_api.py`, `tests/browser.mjs` | 실제 Kiwi, 선택과 표현 규칙, HTTP, 브라우저 검증 |

### 규칙 자료 관리

`data/linguistics/` 아래 UTF-8 JSON을 편집합니다. 규칙과 공개 선택지의 분석 자료는 서버가 재사용하므로 변경 후 서버를 재시작하세요.

| 파일 | 역할 |
| --- | --- |
| `stopwords.json` | 핵심 단어에서 제외할 단어 목록. 원래 토큰은 모두 유지 |
| `negations.json` | 부사·용언 부정 및 연속 부정 패턴 |
| `intensifiers.json` | 강조와 완화 구분 |
| `contrast.json` | 대조 접속어와 연결 어미, 비교 구문 |
| `time_expressions.json` | 시간과 반복 구분 |

단일 표현은 `forms`와 `pos` 양쪽이 모두 일치해야 합니다. 연속 표현은 `pattern`의 형태소/품사 순서로 비교합니다. 다음은 각 파일에서 사용하는 규칙의 예시입니다.

```json
[
  {"type": "intensifier", "forms": ["매우"], "pos": ["MAG"], "target": "next"},
  {"type": "negation", "pattern": ["지/EC", "않/VX"], "normalized": "지 않다", "target": "previous"}
]
```

`target`을 생략하면 대상 후보를 만들지 않습니다. `없다`가 나온다고 감정을 반전하지 않습니다. `고 싶지 않다` 안의 `지 않다`와 `않다`를 따로 세지 않습니다. 표현은 종류, 정규형, 대상이 같을 때 패널에서만 합산하고 API는 각각의 위치를 반환합니다.

## API 계약

| 요청 | 응답 |
| --- | --- |
| `POST /api/analyze` | `{"text":"분석할 문장"}`을 받아 분석 객체를 바로 반환 |
| `POST /api/chat` | 기존 `message` 요청과 `reply`, `mode` 응답 유지 |
| `POST /api/chat?analyze=true` | 기존 응답에 `analysis` 추가 |
| `POST /api/tests/{test_id}/answer?analyze=true` | 자유 응답형의 현재 문장에만 `analysis` 추가. 선택형과 이전 답은 패널 분석에서 제외 |

독립 API는 공백을 포함한 원문 1~2,000자를 받습니다. 공백뿐인 문장, 길이 초과, 잘못된 타입과 필드는 HTTP 422로 거부합니다. 기존 채팅과 자유 응답은 앞뒤 공백을 제거한 입력으로 동작합니다. 단순 번호는 채팅·자유 응답에서 `analysis: null`을 반환합니다. 독립 분석 API에 직접 보낸 숫자는 형태소 분석 대상입니다.

```powershell
$payload = @{text='요즘 취업 준비가 너무 힘들어요.'} | ConvertTo-Json
$response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri 'http://127.0.0.1:8001/api/analyze' -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($payload))
$result = [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json
$result.morphology | Format-Table
$result.keywords
$result.linguistic_expressions | Format-Table
$result.modules
```

Windows PowerShell에서 한국어가 깨지는 경우를 피하기 위해 응답 원본을 UTF-8로 읽습니다.

### 응답 필드 읽기

- `text`는 분석 원문입니다. `sentences`에는 문장별 `text`, `start`, `length`, `token_start`, `token_count`가 들어갑니다.
- `morphology`의 각 항목은 `form`, `pos`, `pos_name`, `start`, `length`, `lemma`를 갖습니다. `VV-I`처럼 규칙·불규칙 표지가 있는 코드도 그대로 반환합니다. 한국어 설명이 없는 코드는 `pos_name`이 `null`입니다.
- 위치는 첫 글자가 0인 유니코드 코드 포인트 단위입니다. 축약·활용으로 인해 토큰 위치가 겹치거나 길이가 0일 수 있습니다. 토큰의 `form`과 원문 조각이 항상 같지는 않습니다.
- `keywords`는 규칙으로 선별한 단어 배열입니다. TF-IDF 점수나 감정 라벨은 없습니다.
- `linguistic_expressions`에는 `type`, 원문 조각 `text`, 정규형 `normalized`, `start`, `length`, 관련 토큰 인덱스 `token_indices`, 대상 후보 `target`이 들어갑니다. 대상이 불확실하면 `null`입니다.
- `modules`에서 `morphology`는 `kiwi`, `keywords`와 `linguistic_expressions`는 `rules`입니다. `emotion_lexicon`, `emotion_classification`, `topic_classification`, `embeddings`, `test_recommendation`, `rag_retrieval`은 모두 `null`입니다.

예문 “요즘 취업 준비가 너무 힘들어요.”의 실제 토큰은 `요즘/NNG 취업/NNG 준비/NNG 가/JKS 너무/MAG 힘들/VA 어요/EF ./SF`입니다. 여섯 번째 토큰과 강조 표현은 다음과 같습니다.

```json
{
  "form": "힘들", "pos": "VA", "pos_name": "형용사",
  "start": 13, "length": 2, "lemma": "힘들다"
}
```

```json
{
  "type": "intensifier", "text": "너무", "normalized": "너무",
  "start": 10, "length": 2, "token_indices": [4], "target": "힘들다"
}
```

## 검증 결과

아래 10개 문장을 로컬 서버의 독립 분석 API로 보냈고, 모두 HTTP 200 응답을 받았습니다.

| 입력 | 실제 핵심 단어 | 주요 표현 |
| --- | --- | --- |
| 오늘 정말 행복해요. | 오늘, 정말, 행복하다 | 오늘은 시간, 정말은 행복하다 강조 |
| 요즘 취업 준비가 너무 힘들어요. | 요즘, 취업, 준비, 너무, 힘들다 | 요즘은 시간, 너무는 힘들다 강조 |
| 전혀 슬프지 않아요. | 전혀, 슬프다, 않다 | 전혀는 강조, 지 않다는 슬프다 부정 |
| 기쁘지만 조금 불안해요. | 기쁘다, 조금, 불안하다 | 지만은 대조, 조금은 불안하다 완화 |
| 친구를 만나고 싶지 않아요. | 친구, 만나다, 싶다, 않다 | 고 싶지 않다는 만나다에 연결 |
| 산책보다는 집에서 쉬고 싶어요. | 산책, 집, 쉬다, 싶다 | 보다는 비교·대조 |
| 그냥 평범한 하루였어요. | 평범하다, 하루 | 탐지 없음. 그냥은 원래 토큰에 유지 |
| 매일 똑같은 일이 반복돼요. | 매일, 똑같다, 일, 반복되다 | 매일은 반복 |
| 공부를 못해서 속상해요. | 공부, 못, 속상하다 | 못은 하다에 연결 |
| 안녕하세요. | 안녕하다 | 부정 표현 없음 |

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
node tests/browser.mjs 8001
```

- Python 기존 32개와 신규 15개, 총 47개가 통과했습니다. 패키지 의존성 충돌은 없습니다.
- Chrome과 Node.js 22로 1440×900, 1024×768, 390×844, 320×640 환경을 확인했습니다. 좁은 화면은 브라우저 에뮬레이션입니다. 패널 열기·닫기, 이전 메시지 선택, 동일 문장 분석 재사용, 긴 문장 100회 반복, 직접 입력과 버튼·번호 구분, 답변 수정, 초기화, 기존 다섯 테스트와 오류 복구를 검증했습니다.
- 화면에는 사용자가 보낸 문장과 분석 결과를 현재 페이지 메모리에만 유지합니다. 새 대화 이전에 시작한 요청이 뒤늦게 도착해도 새 기록에 반영하지 않습니다. 서버에 사용자 원문과 분석 결과를 캐시하지 않습니다.

## 한계와 다음 연결 위치

- Kiwi의 문맥별 품사 분석에 따라 같은 표현도 다르게 분리될 수 있습니다. 표현의 대상은 가까운 용언으로 제한하며 긴 절, 중의적 문장과 반어의 의미는 확정하지 않습니다. 감정·성격 진단과 감정 점수는 제공하지 않습니다.
- `backend/services/language_analysis.py`의 통합 단계에 `backend/nlp/classification.py`의 감정 어휘·분류와 주제 분류, `backend/nlp/embeddings.py`의 임베딩을 순서대로 연결할 수 있습니다. 실제 추천은 검증된 테스트 자료와 함께 서비스 계층에서 처리합니다.
- RAG 검색과 출처 처리는 `backend/rag/retrieval.py`, 이후 응답 생성은 `backend/services/chat.py` 및 `backend/chatbot/`에서 연결합니다. 프롬프트는 `backend/chatbot/prompts/`로 분리합니다.
- 학습 데이터 수집, TF-IDF·SVM 학습, 임베딩 모델, OpenAI 호출, RAG 실행, 최종 캐릭터와 콘텐츠 제작은 이번 범위에서 제외했습니다.
