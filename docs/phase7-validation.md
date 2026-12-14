# 7차 검증 기록

2026-12-15 · Windows x64, 기존 Python 3.13.3 가상환경, Node.js 22.16.0, Chrome 158.0.8127.109. **실제 유료 OpenAI 호출은 0회**입니다. [인수인계](phase7-handoff.md)에 구현 구조, 한도 설정과 허락 후 1회 검증 방법이 있습니다.

## 증상과 원인 검증

| 조건 | 직접 관찰한 결과 |
| --- | --- |
| 수정 전 기존 8001 및 독립 8003 서버 | `POST /api/chat`은 `reply`, `mode`를 반환했습니다. `?analyze=true`에는 `analysis`와 형태소·감정·주제·추천·검색 필드가 있었습니다. 8001의 세션 발급 결과는 `null`이었습니다. |
| 수정 전 새 Chrome 프로필, 8001, 패널을 먼저 연 상태 | 일반 예문에서 답변 말풍선과 분석이 정상 표시됐습니다. 이 상태에서 당시의 현상이 저절로 발생하지는 않았습니다. |
| 수정 전 검색 섹션을 DOM에서 제거하고 다음 문장 전송 | 정상 JSON을 받은 뒤 `TypeError: Cannot set properties of null (setting 'textContent')`가 발생했습니다. 당시 `analysis.js:224`의 `showReferences`에서 시작해 `render → select → attachAnalysis → chat.js:348 → post`로 전파됐습니다. 답변 추가와 입력 잠금 해제가 모두 실행되지 않았습니다. |
| 수정 후 같은 브라우저 시나리오 | 두 경우 모두 HTTP 200의 실제 `reply`와 표시된 답변 문구, 발화와 패널 원문, 형태소 개수와 표 행 수가 일치했습니다. 다음 입력도 가능했습니다. |
| 추가 오류 주입 | 빈 답변은 입력을 복원했고 잘못된 검색 링크는 숨겼습니다. 불완전한 분석에는 답변을 유지하고 안내를 표시했으며 다음 정상 분석으로 복구했습니다. 새 대화 뒤 늦게 도착한 이전 응답은 무시했습니다. |

확인된 결함은 선택적 패널의 예외가 전체 성공 처리를 중단시킨다는 점입니다. 재부팅 전후 사용한 탭의 콘솔·응답 원본·캐시 사본이 없어서 그때의 직접 촉발 조건까지 특정하지 못했습니다. 캐시가 원인이었다고 단정할 수 없습니다. 수정한 서버에서 HTML·JS·CSS의 `Cache-Control: no-cache`와 채팅·세션의 `no-store`도 확인했습니다.

## 자동 검사

| 항목 | 결과 |
| --- | --- |
| Python 전체 | 수정 전 87개 통과. 최종 **94개 통과**, 실패·오류·건너뜀 0개, 40.080초. 최종 실행 때는 Chrome 검사도 진행 중이었습니다. |
| Python 문법·환경 | `compileall` 성공, `pip check` 충돌 없음, 직접 의존성 12개의 고정 버전이 설치본과 일치 |
| JavaScript | `frontend/js/`의 모듈 5개와 `tests/browser.mjs` 모두 `node --check` 통과 |
| 실제 로컬 모델 | Kiwi, KOTE TF-IDF + LinearSVC 44개 레이블, 자체 사전 609개와 원본 회귀 37건, 문맥·종합 감정, E5 384차원, 주제 8종, 테스트 추천 연결 |
| 모델 미연결 | 별도 프로세스의 경로만 변경했습니다. KOTE·E5 모두 없을 때 모델·주제·검색 모듈은 `null`, 자료는 `unavailable`, 추천은 보류였습니다. 같은 피로 예문의 개발 답변과 형태소 12개, 사전·문맥은 유지됐습니다. |

### 재현 절차

프로젝트 루트에서 별도 PowerShell 창을 사용합니다. 기존 `.env` 파일은 바꾸지 않습니다. 다음 환경변수는 해당 창에만 적용됩니다. 8003에 이미 최신 개발 서버가 열려 있으면 마지막 줄은 생략합니다.

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:CHAT_MODE = 'development'
$env:OPENAI_API_KEY = ''
.\.venv\Scripts\python.exe -m compileall -q backend scripts tests
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Get-ChildItem -LiteralPath frontend/js -Filter *.js | ForEach-Object { node --check $_.FullName }
node --check tests/browser.mjs
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8003 --no-access-log
```

다른 PowerShell 창에서 실행합니다.

```powershell
node tests/browser.mjs 8003 --require-model --require-e5
```

미연결 환경은 위의 개발 모드 환경변수를 적용한 창에서 다음 명령으로 재현합니다. 실제 파일을 옮기거나 삭제하지 않습니다. 그 다음 다른 창에서 `node tests/browser.mjs 8005`를 실행합니다. 이번에 사용한 8005 서버는 종료했습니다.

```powershell
.\.venv\Scripts\python.exe -c "from backend.nlp import classification,embeddings; from backend.config import ROOT_DIR; import uvicorn; classification.MODEL_PATH=ROOT_DIR/'missing-for-test.joblib'; embeddings.MODEL_DIR=ROOT_DIR/'missing-for-test'; uvicorn.run('backend.main:app', host='127.0.0.1',port=8005,access_log=False)"
```

## 실제 검색

검증용으로 작성한 예문을 로컬 `POST /api/chat?analyze=true`에 보냈습니다. 새 프로세스에서 첫 예문에 11.600초가 걸렸습니다. 최종 서버에서 준비 후 아래 다섯 건은 각각 0.036, 0.043, 0.031, 0.029, 0.022초였습니다. HTTP와 응답 본문 읽기를 포함하며 외부 생성과 화면 표시는 제외했습니다. 단일 PC에서 한 번씩 측정한 값입니다.

| 예문 | 상태 | ID와 코사인 유사도 |
| --- | --- | --- |
| 감정이 복잡해서 뭐가 슬픈지 모르겠어요 | `matched` | `er_emotion_needs` 0.876640 · `er_nonjudgmental_acceptance` 0.872976 · `er_emotional_granularity` 0.871120 |
| 요즘 스트레스로 지치고 피곤해서 쉬고 싶어요 | `matched` | `sfbt_exception_question` 0.875871 · `sfbt_scaling_question` 0.873478 · `sq_distress_pacing` 0.866882 |
| 고민이 있어요 | `matched` | `sfbt_miracle_question` 0.863017 · `sfbt_scaling_question` 0.859148 |
| 안녕하세요 | `skipped` | 인사로 검색 생략 |
| 오늘 점심은 김치찌개 먹었어 | `no_match` | 검색 후 기준 미달, 전달 자료 0건 |

첫 예문은 감정 인식 및 자기 탐색 접근의 [감정과 욕구](https://www.apa.org/pubs/books/4317434), [정서 수용](https://pmc.ncbi.nlm.nih.gov/articles/PMC6188704/), [정서 세분화](https://pmc.ncbi.nlm.nih.gov/articles/PMC8355493/)에 연결됐습니다. 피로 예문에서는 감정·스트레스 주제와 공통 후보 ‘지침’, **일상 속 휴식 습관** 추천을 확인했습니다. 위기 표현과 테스트 자유 응답에서는 검색을 생략했습니다. 유사도는 확률이나 검색 정확도와 구분해야 합니다.

### 자료와 출처

- [지식 파일](../data/psychology/psychology_knowledge.json) 36건을 읽어 6개 접근법 각 6건, 고유 ID 36개, 고유 HTTPS URL 15개와 창작 예시 표시를 확인했습니다. 전 항목의 ID별 출처 제목·저자·URL을 [출처 명세의 문헌과 매핑](PSYCHOLOGY_SOURCES.md)과 대조했습니다.
- 외부 서지 확인에서는 2개 페이지의 제목을 직접 확인했습니다. 나머지 13개는 직접 열 때 브라우저 확인 화면이 나타나 NCBI·PubMed 검색 결과에서 식별자와 제목을 대조했습니다. 문헌 전문, 라이선스나 각 요약의 학술적 타당성을 전부 재검토하지는 않았습니다.
- 중복 ID, 빈 자료, 잘못된 URL과 창작 표시 오류, 색인 실패, 후보 수·점수·격차 조건을 검사했습니다. 질의 벡터 한 번 생성과 공개 색인 재사용을 확인했습니다. 별도 검색 정답 집합에 대한 성능 평가는 수행하지 않았습니다. 6차 주제 임계값과 평가 자료는 변경하지 않았습니다.

## OpenAI 모의 검증

1. `tests/test_rag_chat.py`는 설치된 OpenAI 3.69.0의 비동기 Responses 호출을 HTTPX2 2.18.1의 `MockTransport`로 받았습니다. 모델, `reasoning.effort=none`, `store=False`, 최대 출력 256, 재시도 0, 앞선 대화 전달과 전화번호·이메일 가림을 확인했습니다.
2. `tests/test_api.py`는 실제 임시 로컬 HTTP 서버에서 외부 전송 함수를 모의 처리했습니다. 세션 발급, 미선택 개발 응답, 위기 시 호출 0회, 검색 3건과 전송 ID 일치, 인사 때 빈 자료, 두 번째 발화의 이전 대화, 요청 한도와 사용량을 검사했습니다. 모의 사용량 입력 180·출력 20토큰은 설정상 0.0000325달러, 표시값 0.000033달러였습니다. 실제 결제는 없었습니다.
3. 키 없음, 세션 만료·중복 요청, 토큰·횟수·예상 비용 초과, 시간 초과, 429, 불완전한 출력, 진단·출처·점수 패턴, 사용량 누락을 검사했습니다. 예외 원문과 키를 답변으로 보내지 않는지 확인했습니다. 로컬 분석기 예외도 일반 답변과 안전 안내를 막지 않았습니다.
4. 브라우저는 AI 세션을 담은 실제 네트워크 전송을 막았습니다. 모의 AI 답변에는 로컬 개발 API의 실제 분석을 붙여 최근 3쌍, 사용량, 테스트 답변 분리, 오류·위기 후 해제와 새 대화를 검사했습니다.

## Chrome 화면 검증

새 임시 프로필로 8003과 8005에서 모두 통과했습니다. 기존 8001 서버에서도 수정된 정적 화면으로 `node tests/browser.mjs 8001 --require-model --require-e5`를 다시 실행해 통과했습니다. 8001의 기존 프로세스는 재시작하지 않았습니다. 수정된 백엔드까지 포함한 검증 기준은 8003입니다. 초기 샌드박스 안에서 Chrome 연결이 종료되어 로컬 검증용 Chrome을 별도 실행했습니다. 최종 검사에서 처리되지 않은 JavaScript 예외는 없었습니다.

- 1440×900, 1024×768, 390×844, 320×640에서 가로 넘침을 확인했습니다. 좁은 화면은 Chrome 화면 크기 에뮬레이션입니다.
- 전송 버튼, Enter·Shift+Enter, 한글 조합, 네트워크 실패 뒤 입력 복원, 과거 말풍선 선택, 패널 열기·닫기, 긴 문장, 새 대화·새로고침과 이전 요청 차단을 검사했습니다.
- API 결과와 화면의 감정 태그·결정 점수, 형태소·품사, 표현, 검색 결과 ID·제목·접근법·유사도·저자·문헌 링크를 대조했습니다. 주제 상위 3개, 추천 시작·거절·재추천 억제·완료 제외를 확인했습니다.
- 단일 선택, 그림과 대체 표시, 합계 계산, 감정 카드 선택 수, 자유 응답과 결과 카드, 이전 답 수정·중복 제출·일시 정지·복귀·중단·재시작·재검사와 HTML 텍스트 처리도 통과했습니다.

실제 계정의 인증·모델 접근권한·응답 속도·다중 턴 품질·청구액과 실물 모바일 기기는 검증하지 않았습니다. 다음 단계용 7개 테스트와 동물 이미지·마스코트, AI 개인화 결과 카드는 이번 검증 범위에 들어가지 않습니다.
