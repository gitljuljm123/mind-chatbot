# 마음의 언어 6차 인수인계

기준 커밋은 `75438c5`입니다. 기존 FastAPI 앱과 Vanilla JS 채팅을 확장했습니다. 예제 5개를 그대로 사용하며 실제 심리검사나 의료적 판단을 제공하지 않습니다. [검증 기록](phase6-validation.md)과 [콘텐츠 규격](test-content-guide.md)도 참고하세요. 과거 문서에서 임베딩과 추천을 향후 작업으로 분류한 부분은 6차에서 달라졌습니다.

## 이 PC에서 바로 확인하기

서버가 열려 있으면 [로컬 앱](http://127.0.0.1:8004/)을 새로고침하세요. 꺼져 있다면 프로젝트 루트 PowerShell에서 다음을 실행합니다.

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8004 --no-access-log
```

1. **새 대화**에서 “요즘 스트레스로 지치고 피곤해서 쉬고 싶어요”를 보내세요. 최초 분석은 모델과 인덱스를 준비하는 동안 기다려야 합니다. 개발 모드 답변 아래 **일상 속 휴식 습관**이 보입니다.
2. **언어 분석 → 대화 주제와 추천 → 상위 주제와 점수 보기**에서 임베딩 연결, 감정·스트레스, 상위 3개 유사도와 점수 구성을 확인합니다. 모바일에서는 패널을 닫고 카드로 돌아옵니다.
3. **나중에 할게요**를 누르고 같은 문장과 “걱정이 많아서 마음이 너무 무거워요”를 차례로 보냅니다. 같은 주제의 추천이 보류됩니다. 패널에서 해당 말풍선의 보류 사유를 볼 수 있습니다.
4. “주말에 시간이 남으면 뭘 하며 쉴까”를 보내면 주제가 일상·여가로 바뀌고 **나에게 한 시간이 생긴다면**이 나옵니다. **시작하기**를 누르고 완료하세요. 같은 말을 다시 보내면 완료한 항목이 제외됩니다. 왼쪽 목록의 직접 재검사는 가능합니다.
5. 새 대화를 시작하고 걱정 문장을 보내면 **오늘의 마음 카드**가 나옵니다. “안녕하세요”와 “저녁에 라면 끓여 먹었어”는 추천하지 않습니다.

## 다른 PC와 설치

Windows x64 Python 3.13.3의 기존 가상환경을 사용했습니다. 새 PC의 환경 준비와 KOTE 관련 조건은 [README](../README.md)를 따릅니다. E5는 KOTE와 독립적으로 동작합니다.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.download_e5
```

- [공식 모델 카드](https://huggingface.co/intfloat/multilingual-e5-small)와 [공식 ONNX 파일](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx)을 사용합니다. Sentence Transformers 및 CPU PyTorch 조합도 검토했습니다. 공식 ONNX를 사용할 수 있어 별도 변환과 GPU 패키지가 필요 없는 ONNX Runtime 1.32.0과 tokenizers 0.23.3을 설치했습니다. 기존 NumPy 2.5.5를 직접 의존성에 명시했습니다.
- 다운로드 명령만 공개 저장소에 접근합니다. 고정 리비전의 모델 470,268,510바이트와 토크나이저 17,082,730바이트를 SHA-256 검증 후 `.cache/multilingual-e5-small/`에 둡니다. 이미 유효하면 재사용합니다. 이 폴더는 기존 Git 제외 대상입니다. 서버는 설치나 다운로드를 시도하지 않습니다.
- 앱에서 임베딩 미연결이 보이면 위 세 명령으로 의존성과 파일을 확인하고 프로세스를 재시작하세요. 모델 로딩 실패도 프로세스 안에서 기억합니다. 주제 자료나 테스트 카탈로그에 문제가 생기면 해당 분석을 보류합니다.

## 서버에서 한 문장을 처리하는 순서

1. `backend/services/language_analysis.py`가 기존 Kiwi, 감정 모델, 사전, 문맥과 종합 감정 판단을 한 번 수행합니다.
2. `backend/nlp/embeddings.py`가 CPU 세션과 토크나이저를 재사용합니다. 최대 512토큰으로 자르고 한 배치에 최대 8개를 넣습니다. 패딩을 제외한 토큰 평균을 L2 정규화합니다. 결과는 문장마다 384차원이며 정규화된 벡터의 내적이 코사인 유사도입니다.
3. 대칭 비교인 사용자 문장과 대표 문장에는 양쪽에 모두 `query: `를 붙입니다. `backend/nlp/topics.py`는 `data/topics/topics.json`의 8개 주제별 발화 10개 중 가장 가까운 3개의 유사도 평균을 구합니다. 진학과 구직처럼 한 주제 안에서도 표현이 갈려 전체 평균에 묻힐 수 있고, 최고값 하나만 쓰면 우연히 비슷한 한 문장에 민감하기 때문입니다. 설명은 작성자용이며 키워드는 테스트 연결에 씁니다.
4. `backend/services/recommendations.py`는 같은 발화 벡터로 테스트를 검색합니다. 검증된 각 JSON의 `title, intro, category, keywords, emotions, topics, search_description`을 공백으로 연결해 `passage: `를 붙입니다. 발화 벡터는 요청 안에서만 사용합니다. 서버가 재사용하는 벡터는 대표 문장과 공개 테스트 자료뿐입니다.
5. `data/topics/settings.json`에서 상위 개수, 주제 판정 기준, 가중치, 의미 점수 범위, 추천 하한과 감정 표현 대응을 조정합니다. 프로세스 재시작 시 JSON 목록을 다시 구성하므로 새 ID나 개수를 코드에 등록할 필요가 없습니다. 교체 시 전체 파일의 관련 ID와 스키마 검증을 통과해야 합니다.

### 점수와 보류

| 요소 | 기본 가중치 | 계산 |
| --- | ---: | --- |
| 의미 | 0.60 | 테스트 코사인에서 0.82를 빼고 0.08로 나눈 뒤 0~1로 제한 |
| 주제 | 0.25 | 확정 주제 이름·키워드와 테스트 topics·keywords 사이에 일치 항목이 있으면 1, 없으면 0. 확정 주제 또는 테스트 topics가 없으면 제외 |
| 감정 | 0.15 | 5차 종합 후보와 테스트 emotions의 일치 여부를 1 또는 0으로 계산. 한쪽이 비면 제외 |

예를 들어 피곤함은 지침, 걱정은 불안에 대응시킵니다. KOTE 원점수를 더하지 않습니다. 부정·제3자·과거 등 문맥에서 제외된 감정은 사용하지 않으며 종합 판단이 `withheld`이면 추천 자체를 보류합니다. 감정 후보가 없으면 의미와 주제를 각각 0.60/0.85와 0.25/0.85로 계산합니다. 요소별 유효 가중치 합은 1입니다. 유사도와 점수는 확률이나 정확도가 아닙니다.

주제 1위 평균이 0.87 미만이거나 1·2위 차이가 0.001 미만이면 주제를 확정하지 않습니다. 직접 테스트를 요청할 때는 주제 없이도 채점할 수 있습니다. 위기 가능 표현·거절·일상 대화에 규칙을 적용합니다. 최상위 후보의 코사인이 0.84 미만이거나 추천 점수가 0.57 미만이면 추천하지 않습니다. 거절 또는 완료로 1위가 제외되면 더 낮은 후보를 대신 노출하지 않습니다.

## API와 화면

- 기존 `POST /api/chat` 기본 응답은 그대로입니다. `POST /api/analyze`, `/api/chat?analyze=true`, 자유 응답 `/api/tests/{id}/answer?analyze=true`에서 `backend/schemas/language.py`의 확장 분석을 제공합니다. 단순 번호는 기존처럼 분석을 건너뜁니다.
- `modules.embeddings`는 모델 이름 또는 null입니다. `topic_classification`의 `primary, scores, top3, hold_reason`은 확정 주제, 전체 유사도, 상위 3개와 보류 사유입니다. 미연결 시 주제 객체가 null입니다. 전체 벡터는 보내지 않습니다.
- `test_recommendation`은 한 발화에 대한 후보 또는 보류 사유입니다. `test_id, title, reason, hold_reason, declined, cosine, score, components, weights`를 제공합니다. 계산 전 보류하면 점수는 비어 있습니다. 자유 응답 API는 추천을 보류합니다.
- `frontend/js/recommendations.js`에서 현재 탭의 진행·일시 정지·완료·거절과 최근 추천을 확인합니다. 한 번 노출하면 다음 분석 발화 한 번을 쉬고 같은 주제에서는 동일 후보를 반복하지 않습니다. 거절은 다른 주제가 확정될 때 해제합니다. `chat.js`에서 기존 소개 카드를 재사용합니다. 시작을 누르면 기존 문항 흐름으로 들어가고 새 메시지나 테스트를 열면 이전 추천 카드를 거둡니다.
- `analysis.js`에서 말풍선별 판정을 분리합니다. 동일 문장 분석을 재사용해도 현재 세션 조건을 다시 확인합니다. 서버에는 완료·거절 이력이 없으므로 독립 API 후보와 실제 화면 표시가 다를 수 있습니다. 새 대화와 새로고침은 이력을 지웁니다.

## 변경 파일 목록

저장소 기준 신규 12개, 수정 15개입니다. 로컬 가상환경과 캐시 파일은 집계에서 제외했습니다.

| 구분 | 신규 | 수정 |
| --- | --- | --- |
| 백엔드 | `backend/nlp/topics.py`, `backend/services/recommendations.py` | `backend/nlp/embeddings.py`, `backend/services/language_analysis.py`, `backend/schemas/language.py`, `backend/api/psychology_tests.py` |
| 데이터 | `data/topics/topics.json`, `data/topics/settings.json` | 없음 |
| 화면 | `frontend/js/recommendations.js` | `frontend/index.html`, `frontend/css/style.css`, `frontend/js/chat.js`, `frontend/js/analysis.js` |
| 설치와 평가 | `scripts/download_e5.py`, `scripts/evaluate_topics.py` | `requirements.txt` |
| 검증 | `tests/test_semantics.py`, `tests/fixtures/topic_dev.json`, `tests/fixtures/topic_eval.json` | `tests/test_api.py`, `tests/test_language.py`, `tests/test_emotion.py`, `tests/browser.mjs` |
| 문서 | `docs/phase6-handoff.md`, `docs/phase6-validation.md` | `README.md`, `AGENTS.md` |

## 7차 연결 지점

`backend/rag/retrieval.py`에서 허용된 공개 문서만 `SemanticIndex`의 passage로 구축하고 `search`의 행 번호를 문서 ID·출처에 연결할 수 있습니다. 검색에 같은 질의를 쓴다면 통합 서비스 안에서 벡터를 재사용하고 응답·로그에는 남기지 않습니다. GPT 응답은 `backend/services/chat.py`, `backend/chatbot/`, `backend/chatbot/prompts/`에 연결할 수 있습니다. 추천 문구 생성은 `recommendations.explanation`에 분리했습니다. 향후 응답에 추천을 넣을 때는 브라우저의 거절·진행 여부를 먼저 반영해야 합니다.

이번 단계는 규칙 기반 안내와 단일 발화 분석까지입니다. GPT 호출, RAG 검색, 마스코트 적용, KOTE 재학습, 사전·최종 콘텐츠 변경은 수행하지 않았습니다. 기존 자료와 전체 통합 문서는 유지했습니다.
