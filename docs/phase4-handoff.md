# 마음의 언어 4차 개발 인수인계

2026년 12월 14일. 기존 3차 프로젝트와 학습 파일 제외 설정이 있는 `main`의 `e4146ba`에서 이어서 작업했습니다. 현재 PC에서 KOTE 원본 확인, 단일 다중 감정 분류기 학습, 평가, API 및 화면 통합, 회귀 검증까지 완료했습니다. 커밋·푸시는 수행하지 않았습니다.

[프로젝트 소개](../README.md) · [개발 원칙](../AGENTS.md) · [학습 보고서와 44개 매핑](emotion-model.md) · [3차 기록](phase3-handoff.md) · [테스트 JSON 작성법](test-json.md)

## 이 PC에서 바로 시연하기

검증 당시 기존 8000번과 8001번 서버를 유지하고 **[4차 앱을 8002번에서 실행](http://127.0.0.1:8002/)** 했습니다. 이전 포트에서 최신 화면 파일만 표시될 수도 있으므로 아래 방법으로 API의 모델 이름을 확인하세요. 현재 PC에는 이미 의존성과 학습 결과가 준비되어 있습니다.

서버가 꺼져 있으면 PowerShell에서 실행합니다. 이 명령은 학습을 시작하지 않습니다.

```powershell
Set-Location -LiteralPath 'C:\Users\ljulj\OneDrive\바탕 화면\newPr'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8002 --no-access-log
```

1. 브라우저에서 오른쪽 위 **언어 분석**을 엽니다. 첫 화면에는 문장을 입력하라는 안내가 나옵니다. 좁은 화면에서는 입력 후 패널을 여세요.
2. `기쁘지만 한편으로는 걱정돼요.`를 전송합니다. 첫 요청에서 Kiwi와 모델을 로딩합니다. 이 PC에서 서버 재시작 직후 첫 분석 HTTP 응답은 약 6.37초였습니다. 채팅 답변은 개발 모드 그대로이고 오른쪽에는 상위 **불안**, **기쁨**과 세부 **불안/걱정**, **기쁨**이 나왔습니다.
3. **모델 결정 점수 보기**를 엽니다. 44개 원점수가 높은 순서대로 표시됩니다. 이 문장의 두 양수 점수는 1.1075와 0.0500입니다. 값은 확률이나 감정의 강도를 나타내지 않습니다.
4. `전혀 슬프지 않아요.`를 보냅니다. 부정 표현을 감지했어도 모델은 ‘슬픔’을 예측했습니다. 규칙 기반 언어 표현과 학습 모델의 역할 및 한계를 보여 주는 예입니다. 이전 말풍선의 파형 버튼으로 앞선 문장과 비교하세요.
5. `혼자 있는 시간이 길어져서 외로워요.`에서는 ‘없음’도 다른 레이블과 같이 나옵니다. `zqzcxvksjfhq`처럼 학습 특성과 겹치지 않는 입력은 **판단 보류**로 표시됩니다. 모델 파일이 없을 때는 **모델 미연결**로 표시됩니다.
6. **숲속에서 발견한 집**에서 자유롭게 문장을 입력합니다. 현재 답만 분석됩니다. **이전 문항**을 누르면 되돌린 답과 해당 분석이 목록에서 빠집니다. 선택형 테스트, 번호만 보낸 답과 버튼은 분석을 바꾸지 않습니다.
7. **새 대화** 또는 새로고침으로 기록을 지웁니다. 대화, 결과와 분석은 현재 페이지에서만 유지합니다. 입력을 모델 학습에 추가하지 않습니다.

## 실제 시연 출력

아래는 지정된 문장 10개를 8002번 서버의 `POST /api/analyze`로 보낸 결과입니다. 원본 KOTE 평가와 별개의 정성 확인입니다. 10건 모두 HTTP 200이었고 판단 보류는 없었습니다. 세부 점수는 양수인 항목 전부를 소수점 넷째 자리로 반올림했습니다. API에는 음수와 0도 포함됩니다.

| 번호 | 시연 문장 | 상위 그룹 | 활성 세부 레이블과 결정 점수 |
| ---: | --- | --- | --- |
| 1 | 오늘 시험에 합격해서 정말 행복해요. | 기쁨, 피로, 감사·존경, 호의·애정, 감동·감탄, 기대·관심, 평온 | 행복 1.1394, 기쁨 0.6777, 힘듦/지침 0.5673, 고마움 0.5333, 아껴주는 0.4086, 감동/감탄 0.3336, 환영/호의 0.1786, 즐거움/신남 0.1780, 기대감 0.1385, 편안/쾌적 0.0845 |
| 2 | 요즘 취업 준비가 너무 불안해요. | 불안, 피로, 기대·관심, 호의·애정 | 불안/걱정 0.6463, 힘듦/지침 0.4512, 기대감 0.4268, 아껴주는 0.1869 |
| 3 | 친구와 싸워서 너무 화가 나요. | 분노 | 화남/분노 0.2952, 짜증 0.0007 |
| 4 | 혼자 있는 시간이 길어져서 외로워요. | 부담·내키지 않음, 감정 없음, 피로 | 귀찮음 0.5429, 없음 0.3207, 힘듦/지침 0.1732 |
| 5 | 요즘 아무것도 하기 싫고 지쳐요. | 피로, 부담·내키지 않음, 슬픔, 기타, 불안, 자책·자기비하 | 힘듦/지침 1.8967, 귀찮음 1.0080, 슬픔 0.7178, 서러움 0.5777, 부담/안_내킴 0.4217, 재미없음 0.4063, 불안/걱정 0.3572, 패배/자기혐오 0.3078 |
| 6 | 기쁘지만 한편으로는 걱정돼요. | 불안, 기쁨 | 불안/걱정 1.1075, 기쁨 0.0500 |
| 7 | 오늘 점심은 김밥을 먹었어요. | 기쁨, 호의·애정, 안심·신뢰, 감동·감탄 | 기쁨 0.8883, 환영/호의 0.8737, 즐거움/신남 0.5638, 뿌듯함 0.5179, 행복 0.3607, 안심/신뢰 0.0840, 감동/감탄 0.0610 |
| 8 | 전혀 슬프지 않아요. | 슬픔, 부담·내키지 않음, 당혹감, 연민 | 슬픔 1.1191, 안타까움/실망 0.4306, 부담/안_내킴 0.0287, 당황/난처 0.0270, 불쌍함/연민 0.0154 |
| 9 | 정말 기대되고 설레요. | 기대·관심, 감동·감탄, 기쁨, 호의·애정 | 기대감 2.1787, 감동/감탄 1.0562, 즐거움/신남 0.9570, 기쁨 0.9320, 행복 0.1889, 신기함/관심 0.0768, 환영/호의 0.0143 |
| 10 | 친구에게 실망해서 마음이 아파요. | 슬픔, 연민, 불안, 호의·애정, 감정 없음 | 슬픔 2.0113, 안타까움/실망 1.2360, 불쌍함/연민 0.8697, 불안/걱정 0.4776, 아껴주는 0.2625, 서러움 0.1446, 없음 0.1221, 절망 0.0713 |

‘불안/걱정’과 ‘기쁨’처럼 여러 표현을 동시에 잡는 경우도 있고, 합격을 기뻐하는 문장에 ‘힘듦/지침’을 함께 붙이는 경우도 있습니다. 외로움은 직접 대응하는 KOTE 레이블이 없습니다. 김밥을 먹었다는 사실에 기쁨을 예측했고 부정문에서도 슬픔이 가장 높았습니다. 온라인 댓글 하나에 평균 약 8개 레이블이 있는 원본 분포와 짧은 구어체의 차이, unigram·bigram의 좁은 범위를 고려해야 합니다. 추가 태그를 수작업으로 제거하거나 부정 규칙으로 점수를 반전하지 않았습니다.

## 학습 결과

원본은 헤더 없는 UTF-8 TSV입니다. ID, 댓글, 쉼표로 구분한 감정 ID 목록이 들어 있습니다. train 40,000건 전부로 단일 분류기를 만들었고 val과 test에는 학습된 변환기만 적용했습니다. 공백 정리 후 train과 val에 같은 문장이 하나 있어 검증용 주 지표에서만 이를 제외했습니다. 원본의 분할과 파일은 유지했습니다.

| 평가 범위 | 문장 | Micro Precision | Micro Recall | Micro F1 | Macro F1 | Hamming Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 모델 검증 (중복 제외) | 4,999 | 0.514557 | 0.569447 | 0.540612 | 0.457785 | 0.173153 |
| 모델 검증 (원본 전체) | 5,000 | 0.514506 | 0.569512 | 0.540614 | 0.457817 | 0.173164 |
| 모델 최종 테스트 | 5,000 | 0.516239 | 0.567224 | 0.540532 | 0.457603 | 0.173800 |
| 서비스 검증 (중복 제외) | 4,999 | 0.514538 | 0.569294 | 0.540533 | 0.457674 | 0.173162 |
| 서비스 최종 테스트 | 5,000 | 0.516302 | 0.567098 | 0.540509 | 0.457547 | 0.173777 |

[평가 JSON](../reports/emotion_metrics.json)에서 전체 설정과 분포를, [CSV](../reports/emotion_classification_report.csv)에서 레이블별 지표를 볼 수 있습니다. [모델 문서](emotion-model.md)에 44개 ID와 그룹 배정 기준, 전처리, 속도, 레이블별 차이를 정리했습니다. 80,000차원으로 학습했고 모델은 25.23 MiB입니다. 학습과 평가 및 저장은 총 137.55초, 예열 후 전체 언어 분석 중앙값은 문장당 약 7.02ms였습니다.

## API 확인 방법

서버가 실행 중인 상태에서 별도 PowerShell로 확인합니다. Windows PowerShell의 한글 표시를 위해 응답을 UTF-8로 읽습니다.

```powershell
$payload = @{text='기쁘지만 한편으로는 걱정돼요.'} | ConvertTo-Json
$response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri 'http://127.0.0.1:8002/api/analyze' -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($payload))
$result = [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json
$result.modules
$result.emotion_classification | Select-Object model,method,abstained,abstention_reason,no_emotion,groups,labels
$result.emotion_classification.scores | Format-Table id,label,group,score
```

| API | 결과 위치 |
| --- | --- |
| `POST /api/analyze` | 원문, 문장, 형태소, 핵심 단어, 언어 표현과 함께 `emotion_classification` |
| `POST /api/chat?analyze=true` | `analysis.emotion_classification` |
| `POST /api/tests/woodland_house/answer?analyze=true` | 자유 응답 현재 문장의 `analysis.emotion_classification` |

- 모델 연결 시 `modules.emotion_classification`은 `kote-linear-svc-v1`입니다. 결과의 `method`는 `Kiwi + TF-IDF + SVM (LinearSVC)`입니다. `scores`에는 `id`, `label`, `group`, `score`가 있습니다. `labels`에는 활성 레이블, `groups`에는 해당 그룹을 중복 없이 담습니다.
- `no_emotion=true`는 ID 24 ‘없음’이 활성화된 경우입니다. 다른 레이블과 동시에 나올 수 있습니다. 중립 판정을 하지 않습니다.
- `abstained=true`이면 활성 레이블과 그룹은 비어 있습니다. `abstention_reason`은 모델 어휘에 속한 특성이 없는 경우 `no_features`, 양수 점수가 없는 경우 `no_positive_scores`, 정상 예측 시 `null`입니다. 영벡터의 점수는 절편만 반영하므로 그대로 표시하되 레이블을 활성화하지 않습니다.
- 모델 부재, 검증 실패, 추론 오류 시 감정 결과와 모듈 이름은 모두 `null`입니다. 기존 형태소와 규칙 결과는 남습니다. 번호만 보낸 채팅과 자유 응답의 `analysis`는 기존처럼 `null`입니다. 분석 옵션을 생략한 채팅과 테스트의 기본 응답과 결과 계산에는 변화가 없습니다.

## 다른 PC 및 재학습 절차

Git 저장소만 복제하면 데이터와 모델이 없는 상태입니다. 이때도 채팅, 다섯 심리테스트와 Kiwi 분석을 사용할 수 있습니다. 감정 분류가 필요하면 사용 권한을 확인한 동일한 원본 5개를 `data/training/raw/kote/`에 두세요. 파일명은 `LICENSE`, `README.md`, `train.tsv`, `val.tsv`, `test.tsv`입니다. Windows x64 Python 3.13.3과 프로젝트 가상환경을 기준으로 합니다.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -u -m scripts.train_emotion_model
```

기존 NumPy 2.5.5와 Kiwi 0.25.1을 유지했습니다. 직접 추가한 패키지는 scikit-learn 1.10.0과 joblib 1.6.0입니다. 새 하위 의존성은 SciPy 1.18.1, threadpoolctl 3.8.0, narwhals 2.31.0, cloudpickle 3.1.3입니다. TSV는 표준 라이브러리로 읽으므로 pandas 설치가 필요 없습니다.

학습이 끝난 뒤 서버를 다시 시작하고 페이지를 새로고침합니다. 환경과 로컬 검증 정보가 맞지 않을 때 외부 joblib이나 검증 파일로 덮어쓰지 마세요. 신뢰하는 원본과 스크립트로 직접 재학습해야 합니다. 서버에 파일 업로드나 모델 경로 설정 API는 없습니다.

## 파일별 역할

| 파일 | 역할 |
| --- | --- |
| `requirements.txt`, `backend/config.py` | 직접 의존성과 프로젝트 기준 경로 |
| `scripts/kote.py`, `scripts/train_emotion_model.py` | 입력 검증, 분할 중복 검사, 전처리, 학습·평가와 저장 |
| `data/emotions/kote_labels.json`, `emotion_groups.json` | 원본 이름과 프로젝트 그룹. 그룹만 변경하면 서버 재시작으로 반영 |
| `backend/nlp/emotion_features.py`, `classification.py` | 공통 특성, 모델 검증과 재사용, 다중 감정·보류 처리 |
| `backend/services/language_analysis.py`, `backend/schemas/language.py` | 토큰 재사용과 분석 응답 규격 |
| `frontend/index.html`, `frontend/js/analysis.js`, `frontend/css/style.css` | 감정 영역, 태그, 접을 수 있는 결정 점수와 모델 상태 |
| `tests/test_emotion.py`, `test_api.py`, `test_language.py`, `browser.mjs` | 실제 모델·API 검증, 모델 부재, 데이터와 화면 회귀 검증 |
| `models/emotion_svm.joblib`, `data/training/processed/emotion_svm.local.json` | 이 PC에서 학습한 모델과 별도 검증 정보. 둘 다 Git 제외 |
| `reports/emotion_metrics.json`, `emotion_classification_report.csv` | 원문이 없는 집계 결과 |
| `README.md`, `AGENTS.md`, `docs/emotion-model.md`, `docs/phase4-handoff.md` | 실행과 유지보수, 학습 명세와 인수인계 |

## 검증과 남은 범위

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
node tests/browser.mjs 8002 --require-model
```

- 수정 전 기존 47개를 확인했습니다. 기존의 두 미연결 검사는 모델이 없는 조건을 명시했습니다. 변경 후 기존 47개와 신규 11개가 모두 통과했고 의존성 충돌도 없었습니다. Git 추적 목록에 원본·모델·검증 파일은 없습니다.
- 실제 Chrome에서 1440×900, 1024×768, 390×844, 320×640 크기로 검증했습니다. 모바일은 에뮬레이션입니다. 모델 연결 서버와 모델 경로가 비어 있는 별도 서버에서 일반 채팅, 다섯 유형, 전송·줄바꿈·조합 중 Enter, 수정, 중단, 재시작, 일시 정지, 중복 방지, 오류 복구와 초기화를 확인했습니다. 패널의 감정 태그와 API를 대조했고 상세 점수, 판단 보류, 미연결 안내와 가로 넘침을 확인했습니다. 미연결 환경을 검증할 때는 브라우저 명령에서 `--require-model`을 생략합니다.
- 감정 어휘 사전, 주제 분류, 임베딩, 추천 모델 및 RAG는 미연결입니다. 외부 AI 호출이나 생성형 응답, 진단, 개인화 심리테스트 해석을 추가하지 않았습니다. 챗봇 응답은 개발 모드이고 심리테스트 예제는 계속 동작 검증용입니다.
