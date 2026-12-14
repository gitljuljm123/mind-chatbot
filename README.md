# 마음의 언어

한국어 대화와 심리테스트를 통해 일상을 돌아보는 인공지능 언어학 기말 프로젝트입니다. 흰색과 녹색을 사용한 로컬 웹 앱으로, 일반 대화와 심리테스트를 비슷한 비중으로 구성했습니다. 재미와 자기 탐색을 위한 활동이며 의료 상담이나 진단을 제공하지 않습니다.

**7차 개발**에서 로컬 심리학 자료 36건 검색과 선택형 OpenAI 대화를 연결했습니다. 기본은 키와 비용 없이 쓰는 개발 모드입니다. **언어 분석 → 심리학 자료 검색**에서 현재 문장과 관련된 자료와 실제 출처를 확인할 수 있습니다. [7차 인수인계](docs/phase7-handoff.md)와 [검증 결과](docs/phase7-validation.md)에 오류 재현과 유료 검증 절차를 정리했습니다.

**6차 개발**에서 로컬 multilingual-e5-small로 대화 주제 8종과 맞춤 테스트 후보를 계산합니다. [6차 인수인계](docs/phase6-handoff.md)와 [평가 및 검증](docs/phase6-validation.md)에 재현 절차와 한계를 정리했습니다.

**5차 개발**에서 프로젝트 자체 감정 어휘 사전 v1.0을 연결했습니다. 오른쪽 패널의 종합 감정 분석은 사전과 모델의 공통 후보, 부정·시간·주체 등 판단 근거를 보여 줍니다. [5차 인수인계](docs/phase5-handoff.md)와 [검증 결과](docs/phase5-validation.md)에 실제 출력과 한계를 정리했습니다.

4차 개발에서 KOTE 댓글 4만 건으로 Kiwi 형태소 기반 TF-IDF + SVM 다중 감정 분류기를 학습했습니다. 오른쪽 **언어 분석** 패널에서 현재 문장의 감정 추정, 형태소와 품사, 핵심 단어, 부정·강도·대조·시간 표현을 확인할 수 있습니다.

[4차 인수인계 및 예문 10개](docs/phase4-handoff.md) · [학습, 전체 매핑과 성능](docs/emotion-model.md) · [모델 평가 JSON](reports/emotion_metrics.json) · [레이블별 지표 CSV](reports/emotion_classification_report.csv)

[3차 개발 인수인계와 시험 절차](docs/phase3-handoff.md) · [2차 심리테스트 기록](docs/phase2-handoff.md) · [테스트 JSON 작성법](docs/test-json.md)

## Windows에서 실행하기

프로젝트 루트의 PowerShell에서 실행하세요. 기존 Windows x64, Python 3.13.3 가상환경을 사용합니다.

```powershell
$env:CHAT_MODE = 'development'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8003 --no-access-log
```

브라우저에서 [마음의 언어](http://127.0.0.1:8003/)를 여세요. 이미 실행 중이면 같은 포트로 다시 띄우지 마세요. 종료할 때는 실행한 터미널에서 Ctrl+C를 누르세요. 다른 포트를 쓰면 주소도 함께 바꿔 주세요. 기존 서버에 변경을 반영하려면 서버를 다시 시작하고 브라우저에서 Ctrl+F5를 누르세요. 새로고침하면 현재 대화가 지워집니다.

이 PC에는 7차 의존성과 E5가 설치돼 있습니다. 처음 설치하거나 이전 버전에서 넘어왔다면 아래 명령으로 의존성을 준비합니다. 마지막 E5 다운로드는 모델이 없고 의미 분석이 필요할 때만 실행하세요.

```powershell
if (-not (Test-Path -LiteralPath .venv)) { py -3.13 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.download_e5
```

다운로드 명령은 공개 모델과 토크나이저 약 487 MB를 SHA-256 검증 후 `.cache/multilingual-e5-small/`에 둡니다. 앱은 자동으로 내려받지 않습니다. 파일이 없거나 로딩에 실패하면 임베딩 미연결 상태로 기존 채팅, 감정 분석, 테스트를 사용할 수 있습니다. 모델이나 JSON을 교체하면 서버를 다시 시작하세요.

## 로컬 모델 준비

이 PC에서는 이미 학습했습니다. **Git에는 KOTE 원본, 전처리 폴더, 학습 모델이 포함되지 않습니다.** 다른 PC에서 감정 분류까지 시연하려면 사용 권한을 확인한 동일한 KOTE 원본 `README.md`, `LICENSE`, `train.tsv`, `val.tsv`, `test.tsv`를 `data/training/raw/kote/`에 두고 프로젝트 루트에서 아래 명령을 실행하세요. 외부에서 받은 joblib 파일이나 검증 파일을 사용하지 마세요.

```powershell
.\.venv\Scripts\python.exe -m scripts.train_emotion_model
```

학습이 끝나면 서버를 다시 시작하세요. `models/emotion_svm.joblib`과 `data/training/processed/emotion_svm.local.json`을 대조해 첫 분석 때 한 번만 읽습니다. 모델이 없거나 검증에 실패하면 **모델 미연결**을 표시하고 채팅, 다섯 테스트, 기존 형태소 분석을 계속 제공합니다. 사용자가 만든 대화를 학습에 사용하지 않습니다.

## 화면 사용법

1. 대화 예시를 누르거나 직접 입력합니다. 버튼 또는 Enter로 전송하고 Shift+Enter로 줄을 바꿉니다. 한글을 조합하는 중에는 Enter로 전송하지 않습니다.
2. 왼쪽 목록에서 카테고리를 고르거나 첫 화면의 바로 시작 카드를 누릅니다. 모바일에서는 왼쪽 위 메뉴나 **전체 보기**로 목록을 엽니다. 바로 시작에는 파일명 순서상 처음 세 개가 표시됩니다.
3. 소개와 안내를 읽고 **시작하기**를 누릅니다. 문항은 한 번에 한 개씩 표시됩니다. 버튼, 번호, 문구 또는 별칭을 사용할 수 있습니다. 예를 들어 첫 테스트에서 `1`, `1번`, `산책`, `저는 산책을 선택할게요`는 모두 같은 선택입니다. 선택이 모호하면 문항을 유지하고 다시 묻습니다.
4. 감정 카드는 원하는 수만큼 골라 **선택 완료**를 누르거나 `1, 3`처럼 입력합니다. 자유 응답은 문장으로 적습니다. **이전 문항**을 누르면 답변을 수정할 수 있습니다. 최종 답변 제출과 동시에 결과가 나오며, 그 뒤에는 다시 검사할 수 있습니다.
5. **일시 정지**를 누르면 일반 대화로 전환됩니다. **이어 하기**를 누르면 작성 중인 답변도 돌아옵니다. **중단**하면 해당 진행을 끝내고 처음부터 다시 시작할 수 있습니다. 한 번에 하나의 테스트만 열 수 있습니다.
6. 결과 카드의 답변 요약, 해석과 관련 테스트를 확인합니다. 카드 아래 후속 질문부터 일반 대화로 돌아갑니다. 관련 테스트는 JSON에 작성한 연결입니다. 같은 테스트를 다시 완료해도 목록의 완료 개수에는 한 번만 포함됩니다.

앱의 대화, 답변 초안, 결과 및 완료 표시는 현재 페이지 메모리에만 남습니다. **새 대화** 또는 새로고침으로 지워집니다. 서버는 공개 콘텐츠와 규칙, 분석기와 모델을 재사용합니다. AI 사용량은 서버 메모리에 임시 집계합니다. 회원가입, DB, 대화 파일, 브라우저 영구 저장소를 사용하지 않습니다. 외부 전송 범위는 아래 설정을 확인하세요.

## 언어 분석 사용법

1. 일반 대화에 `요즘 취업 준비가 너무 힘들어요.`를 보냅니다. 최초 요청은 Kiwi와 로컬 모델, 공개 자료를 준비합니다. 7차 측정에서 첫 채팅 분석에 11.6초가 걸렸으며 PC 부하에 따라 달라집니다.
2. 오른쪽 위 **언어 분석**을 누릅니다. 처음에는 닫혀 있습니다. 넓은 화면에서는 패널을 열어 둔 채 채팅과 테스트를 진행할 수 있습니다. 1,024px 미만에서는 덮개형 패널이 열립니다. 닫기 버튼이나 Esc로 복귀합니다.
3. **요즘**은 시간, **너무**는 강조 표현으로 표시됩니다. 표현을 펼치면 원문의 위치와 연결된 형태소가 보입니다. 화살표 뒤의 대상은 주변 용언으로 추정한 후보입니다. 긴 글에서 같은 표현과 대상은 횟수로 묶어 표시합니다.
4. 아래 표에서 형태소와 원래 Kiwi 품사 코드, 한국어 이름, 기본형, 시작점과 길이를 확인합니다. `행복해요`의 원래 토큰은 `행복/NNG + 하/XSA + 어요/EF`로 보존하고 핵심 단어에는 `행복하다`로 묶습니다. 핵심 단어는 등장 순서대로 중복을 제거하며 TF-IDF 점수는 계산하지 않습니다.
5. **숲속에서 발견한 집**의 문장 답변도 같은 방식으로 표시합니다. 버튼 선택, 선택형 테스트 답변, 번호만 적은 입력은 최근 문장을 덮어쓰지 않습니다. 이전 사용자 말풍선의 파형 버튼이나 패널의 메시지 목록에서 과거 결과를 조회할 수 있습니다.
6. 현재 화면에서 개발 채팅끼리, 테스트 자유 응답끼리 같은 문장의 분석을 재사용합니다. AI 대화는 매번 서버에서 분석합니다. 추천 여부는 매번 다시 확인합니다. 이전 문항으로 돌아가 삭제한 말풍선은 조회 목록에서도 제외됩니다. 새 대화와 새로고침으로 분석 기록도 초기화됩니다.

`감정이 복잡해서 뭐가 슬픈지 모르겠어요`를 보내고 **심리학 자료 검색**을 펼치세요. 제목별로 접근법, 코사인 유사도, 자료 ID와 문헌 링크가 있습니다. [자료 출처](docs/PSYCHOLOGY_SOURCES.md) 15편을 바탕으로 정리한 36건과 창작 대화 예시를 사용합니다. E5가 관련 자료를 2~3건 찾으면 패널에 보여 줍니다. 개발 모드에서는 검색해도 미리 작성한 두 문장으로 답합니다.

새 대화에서 `요즘 스트레스로 지치고 피곤해서 쉬고 싶어요`를 보내세요. **일상 속 휴식 습관** 카드에서 시작하거나 나중에 받기로 할 수 있습니다. **언어 분석 → 대화 주제와 추천 → 상위 주제와 점수 보기**에서 주제별 코사인 유사도와 추천 근거를 확인하세요. 점수는 확률이나 정확도를 의미하지 않습니다.

**종합 감정 분석**에서 후보와 판단 근거를 확인하세요. `전혀 슬프지 않아요.`를 보내면 ‘슬프다’가 부정되어 종합 판단을 보류합니다. `요즘 너무 외로워요.`는 사전에서 외로움을 찾고 KOTE 대응 항목이 없음을 표시합니다. 감정 어휘를 펼치면 원문 위치와 형태소가 보입니다. 사전은 ChatGPT를 활용해 작성한 프로젝트 초안이며 전문 검증 자료가 아닙니다. [사전 안내](MAEUM_README.md)를 참고하세요.

**머신러닝 감정 분류**에서 상위 감정과 세부 감정을 구분하고 **모델 결정 점수 보기**로 44개 원점수를 확인하세요. 예를 들어 `기쁘지만 한편으로는 걱정돼요.`의 이번 실측 결과는 불안/걱정과 기쁨입니다. 여러 레이블이 한꺼번에 나오며 ‘없음’도 독립적으로 예측됩니다. 학습한 표현이 없거나 기준을 넘는 레이블이 없으면 판단을 보류합니다. 점수는 확률이나 감정 강도를 뜻하지 않습니다. 사용자의 실제 감정을 확정할 수 없으며 평범한 문장이나 부정문을 잘못 분류할 수 있습니다.

선택 인식에서는 번호, 문구, 별칭을 먼저 검사합니다. 단일 선택에서 더 확인이 필요하면 Kiwi로 희망 표현과 동작 전체를 비교합니다. 예를 들어 `산책하고 싶어요`는 산책, `산책보다는 집에서 쉬고 싶어요`는 휴식으로 연결됩니다. `산책하고 싶지 않아요`처럼 부정이 있거나 대상을 특정하기 어려운 표현은 다시 확인합니다. 모든 문장의 의미와 부정 범위를 판정하지는 않습니다.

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
- 개발 모드에서는 키가 필요 없습니다. 실제 키는 백엔드의 `OPENAI_API_KEY`에만 두세요. 프론트엔드, Git, 예시 파일에 넣지 마세요.
- 색상은 `frontend/css/style.css`의 `:root`에 있습니다. 로고와 말풍선 아이콘은 `frontend/assets/icons/mark.svg`, 임시 캐릭터는 `frontend/assets/images/sprout.svg`입니다. 같은 경로의 파일을 교체하면 됩니다. 고양이 캐릭터는 추후 교체합니다. 분석 패널의 표시와 메시지 선택은 `frontend/js/analysis.js`에서 담당합니다.

## 선택형 OpenAI 대화와 비용

명시적으로 유료 검증을 허용한 경우에만 [1회 검증 절차](docs/phase7-handoff.md#유료-api-1회-검증)를 따르세요. 서버의 `CHAT_MODE=openai`, 모델·키·한도 설정과 현재 화면의 **OpenAI 유료 대화 사용** 선택이 모두 필요합니다. 체크하지 않은 일반 채팅, 목록과 심리테스트, 독립 분석은 외부로 보내지 않습니다. 대화 중 위기 표현을 감지하면 로컬 안전 안내를 먼저 제공합니다.

동의하면 일반 대화의 현재 발화, 최근 성공한 AI 대화 최대 3쌍, 판정한 주제와 사전·KOTE의 공통 감정 후보, 검색된 참고 자료를 OpenAI로 전송할 수 있습니다. 개인정보를 입력하지 마세요. 패턴 가림에는 한계가 있습니다. `store=False`를 지정하며 제공자의 별도 보관 조건은 [데이터 처리 안내](https://developers.openai.com/api/docs/guides/your-data)를 확인하세요. 체크 해제, 오류, 안전 안내, 초기화 시 후속 대화용 맥락을 지웁니다.

기본 모델은 `gpt-6-luna`입니다. 출력 최대 256토큰, 세션당 1시간·12회·30,000토큰, 단일 서버 프로세스당 40회·예상 0.10달러를 적용합니다. 한도를 넘길 요청은 시작하지 않습니다. AI 선택 영역에 세션의 요청 수, 토큰과 예상 비용을 표시합니다. 실제 결제 내역과 차이가 날 수 있습니다. 모델을 바꾸면 [공식 요금](https://developers.openai.com/api/docs/pricing)을 확인하고 `.env.example`에 설명한 단가를 맞추세요. 서버를 재시작하면 프로세스 집계도 초기화됩니다.

## HTTP API

`backend/main.py`가 화면과 API를 같은 주소에서 제공합니다. 정적 파일은 `frontend/`만 공개합니다.

| 요청 | 동작 |
| --- | --- |
| `GET /`, `GET /static/…` | 채팅 화면 및 정적 파일 |
| `GET /api/health` | `{"status":"ok"}` |
| `GET /api/config` | 공개 설정 `name`, `greeting`, `message_limit` |
| `POST /api/chat/session` | 사용 가능한 경우 임시 `session` 발급, 그 외에는 `null`. 외부 호출 없음 |
| `POST /api/chat` | `{"message":"안녕하세요"}`를 받아 `reply`, `mode` 반환 |
| `POST /api/analyze` | `{"text":"오늘 정말 행복해요."}`를 받아 언어 분석 결과 반환 |
| `POST /api/chat?analyze=true` | 기존 응답에 `analysis` 추가 |
| `POST /api/tests/{test_id}/answer?analyze=true` | 자유 응답형에서 현재 답변의 `analysis` 추가 |
| `GET /api/tests` | `categories`, 소개와 문항을 담은 `tests` 반환. 배점과 결과 매핑은 제외 |
| `POST /api/tests/{test_id}/answer` | 이전 답변과 현재 답변 검증, 선택 인식, 마지막 문항에서 결과 계산 |

독립 분석 API는 원문 그대로 1~2,000자 문자열을 받으며 공백만 있는 값, 잘못된 타입과 추가 필드는 422로 거부합니다. 응답은 `text`, `sentences`, `morphology`, `keywords`, `linguistic_expressions`, `emotion_classification`, `emotion_lexicon`, `emotion_context`, `emotion_fusion`, `topic_classification`, `test_recommendation`, `rag_retrieval`, `modules`로 구성됩니다. 미연결 모듈은 `null`입니다. 채팅·자유 응답에서 단순 번호 전송 시 `analysis`는 `null`입니다. 채팅 분석 자체가 실패하면 `analysis_unavailable: true`를 함께 반환합니다. 선택형은 분석 필드를 추가하지 않습니다.

`rag_retrieval.status`는 `matched`(채택), `no_match`(기준 미달), `skipped`(생략), `unavailable`(미연결)입니다. 채택된 자료만 `matches`에 담고 나머지는 빈 목록과 `reason`을 반환합니다. 실제 검색을 수행했을 때만 `modules.rag_retrieval`이 `e5`입니다.

세션 없는 일반 요청의 기본 응답은 `reply`, `mode` 두 필드입니다. 유료 선택 시 본문에 `session`과 선택적인 `context` 배열을 보냅니다. 각 항목의 `user`와 `assistant`는 각 1~400자이고 최대 3쌍입니다. 모드는 `development`, `openai`, `safety`, `fallback`입니다. 유효한 AI 세션의 성공·실패에는 `usage`로 누적 `requests`, `tokens`, `estimated_usd`(십진 문자열)를 제공합니다.

연결 시 `modules.embeddings`는 모델 이름입니다. `topic_classification`에 주제별 점수와 상위 3개, 주제 또는 보류 사유가 담깁니다. `test_recommendation`은 현재 발화의 후보 한 건과 근거 또는 보류 사유입니다. 완료·거절·진행 상태는 브라우저에서 적용합니다. E5 미연결 시 주제는 `null`이고 추천에는 보류 사유가 담깁니다.

사전 일치 목록 `emotion_lexicon`과 문맥 목록 `emotion_context`는 같은 순서입니다. 빈 배열은 탐지 없음, `null`은 해당 자료 미연결입니다. `emotion_fusion`에는 후보와 공통 항목, 복합 표현 여부, 판단 사유가 담깁니다. 모델 없이도 사전과 문맥 분석은 동작합니다.

연결 시 `modules.emotion_classification`은 `kote-linear-svc-v1`이며 `emotion_classification`에 `model`, `method`, `labels`, `groups`, `scores`, `abstained`, `abstention_reason`, `no_emotion`이 있습니다. 미연결 시 두 값이 모두 `null`입니다. [필드 설명과 API 확인법](docs/phase4-handoff.md)을 참고하세요.

일반 대화와 테스트 문장은 앞뒤 공백을 제외한 1~2,000자입니다. 번호는 1부터 시작합니다. `numbers`와 `text` 중 하나만 보냅니다. 점수형 두 번째 문항의 요청 예시입니다.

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
$env:CHAT_MODE = 'development'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
Get-ChildItem -LiteralPath frontend/js -Filter *.js | ForEach-Object { node --check $_.FullName }
node --check tests/browser.mjs
```

Python 테스트는 임시 로컬 서버로 API와 정적 경로를 검증하고 콘텐츠 오류, 선택 인식, 다섯 유형의 결과, 점수 경계와 사용자 간 분리를 확인합니다. 실제 Kiwi 분석, 원문 위치, 품사, 규칙별 표현 탐지와 중복 분석 방지, 모델 미연결, 검증 실패, 판단 보류, 레이블 매핑과 점수도 확인합니다. 원본이나 모델이 없는 환경에서는 해당 로컬 파일을 요구하는 테스트만 건너뜁니다.

브라우저 검증은 선택 사항입니다. Windows에 Chrome과 Node.js 22가 있으면 서버가 실행되는 동안 별도 PowerShell에서 아래 명령을 실행합니다. 다른 포트를 사용한다면 숫자를 바꾸세요. Chrome 경로가 다르면 `CHROME_PATH` 환경변수로 실행 파일을 지정합니다.

```powershell
node tests/browser.mjs 8003 --require-model --require-e5
```

미연결 환경도 검증하려면 해당 옵션 `--require-model` 또는 `--require-e5`를 생략하세요. 별도의 임시 프로필에서 데스크톱과 모바일 크기로 전송, 키 입력, 오류 복구, 테스트 시작·수정·중단·이어 하기, 중복 클릭, 결과, 초기화를 확인합니다. 앱 실행 자체에는 Node.js가 필요 없습니다.

## 구현 위치와 다음 단계

| 위치 | 역할 |
| --- | --- |
| `backend/config.py`, `backend/api/` | 프로젝트 경로와 환경 설정, HTTP 진입점 |
| `backend/schemas/psychology_test.py`, `test_answer.py` | 콘텐츠 및 답변 규격 |
| `backend/services/test_catalog.py`, `test_progress.py`, `test_results.py` | 콘텐츠 로딩, 답변 순서와 검증, 결과 계산 |
| `frontend/js/chat.js`, `test-session.js`, `cards.js` | 채팅과 요청 제어, 현재 진행 기록, 카드 렌더링 |
| `backend/services/language_analysis.py`, `backend/schemas/language.py` | 통합 분석 순서, API 요청과 결과 규격 |
| `backend/nlp/morphology.py`, `keywords.py`, `expressions.py` | 재사용하는 Kiwi 분석기, 규칙 기반 핵심 단어와 언어 표현 |
| `data/linguistics/*.json` | 편집 가능한 불용어, 부정, 강조·완화, 대조, 시간·반복 규칙. 변경 후 서버 재시작 |
| `backend/nlp/choice_matching.py` | 번호·선택지 문구·별칭 및 형태소 기반 선택 인식 |
| `scripts/kote.py`, `scripts/train_emotion_model.py` | KOTE 검사, 학습, 평가와 저장 |
| `backend/nlp/emotion_features.py`, `classification.py` | 공통 형태소 전처리, 로컬 모델 검증·재사용, 점수와 그룹 변환 |
| `backend/nlp/emotion_lexicon.py`, `emotion_context.py`, `emotion_fusion.py` | 사전 매칭, 문맥, KOTE 비교와 종합 판단 |
| `data/emotions/*.json` | KOTE ID별 이름과 변경 가능한 서비스용 감정 그룹 |
| `frontend/js/analysis.js` | 현재 페이지의 분석 기록과 감정 태그, 점수 보기 |
| `backend/nlp/embeddings.py` | E5 CPU 추론과 정적 의미 검색 |
| `backend/nlp/topics.py`, `data/topics/` | 대표 발화와 주제 분류, 판정 및 추천 설정 |
| `backend/services/recommendations.py`, `frontend/js/recommendations.js` | 발화별 후보 채점과 현재 페이지의 노출 제어 |
| `backend/rag/retrieval.py` | 공개 자료 검증, E5 검색, 문헌 연결, 프롬프트용 요약 |
| `backend/services/chat.py`, `backend/services/safety.py` | 일반 대화 분기와 로컬 안전 안내 |
| `backend/chatbot/` | 개발 답변, OpenAI Responses API, 사용 한도와 `prompts/`의 지시문 |

개인화 기능을 도입할 때는 `calculate_result()`가 만든 기본 결과를 유지하고, `submit_answer()` 이후 서비스에서 현재 세션의 필요한 문맥과 함께 별도 설명을 생성할 수 있습니다. 지금은 일반 대화 이력을 테스트 API에 보내지 않습니다. 자유 응답의 결과 카드는 입력 문장을 모아 보여 주고 미리 작성한 후속 질문을 제공합니다. 언어 분석은 별도 패널에서 볼 수 있습니다. 순위형은 지원하지 않습니다.
