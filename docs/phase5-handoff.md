# 마음의 언어 5차 개발 인수인계

2026년 12월 14일 · 기준 커밋 `8c565b2`. [실제 시연 25문장과 검증 결과](phase5-validation.md) · [1~4차 기록](combined-handoff.md) · [자체 사전 안내](../MAEUM_README.md)

## 이 PC에서 먼저 확인하기

기존 서버를 유지한 채 [5차 앱](http://127.0.0.1:8003/)을 실행했다. 다른 포트에서는 최신 정적 화면과 이전 API가 섞일 수 있다. 서버가 꺼졌다면 기존 프로젝트 루트 PowerShell에서 아래 명령을 실행한다. 추가 설치나 학습은 필요 없다.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8003 --no-access-log
```

1. 오른쪽 위 **언어 분석**을 열고 `기쁘지만 조금 불안해요.`를 전송한다. 종합 후보 기쁨·불안과 복합 표시, 불안 쪽의 완화 단서를 확인한다.
2. `전혀 슬프지 않아요.`에서 원문 밑줄과 부정 표시, 종합 판단 보류를 확인한다. 머신러닝 점수에는 슬픔이 그대로 남아 있다.
3. `요즘 너무 외로워요.`에서 사전의 외로움 태그와 ‘대응 항목 없음’을 확인한다. `마음이 무거워요.`의 어휘 상세를 펼쳐 원문과 사전형, 관련 형태소를 비교한다.
4. `친구가 슬프다고 해서 저도 속상해요.`에서 주체 단서를 살펴보고 이전 말풍선 파형 버튼으로 돌아간다. **숲속에서 발견한 집** 자유 응답도 같은 분석을 제공한다. 새 대화와 새로고침은 분석 이력을 지운다.

## 구조와 계약

- `backend/nlp/morphology.py`의 기존 Kiwi 인스턴스로 사전만 일괄 분석한다. `emotion_lexicon.py`는 원본 609개(명사 232, 용언 265, 구절 112)의 공개 인덱스를 프로세스에서 한 번 준비한다. 입력 문장은 기존 분석 토큰을 재사용한다. 품사와 형태소를 함께 비교하고 조사 변이, 하다 파생형, 보어 조사를 동반한 되다 변이를 허용한다. 문장 안에서 같은 시작점의 긴 일치를 우선하고 겹친 짧은 일치는 건너뛴다. 같은 표현의 별도 출현은 각각 남긴다.
- `backend/nlp/emotion_context.py`는 기존 언어 표현과 사전 규칙을 위치별로 비교한다. `emotion_fusion.py`는 주체와 문맥을 확인한 뒤 모델의 활성 세부 레이블과 비교한다. `tools/maeum_v1/probe.py`와 사전 원본은 변경하지 않았다. ChatGPT로 작성한 어휘 초안이며 전문가가 타당성을 검증한 심리검사 자료가 아니다.
- `backend/services/language_analysis.py`와 `backend/schemas/language.py`가 분석 순서와 응답 규격을 관리한다. `POST /api/analyze`의 최상위와 `POST /api/chat?analyze=true`, `POST /api/tests/{test_id}/answer?analyze=true`의 현재 문장 `analysis`에 같은 필드를 추가했다. 선택형, 단순 번호 및 기본 응답 동작은 유지했다.
- `emotion_lexicon`은 id, text, term, kind, labels, emotions, start, length, token_indices, context_required, internal_operator, evidence를 제공한다. 위치는 0부터 시작하는 유니코드 코드 포인트다. 어간과 원문 어절 길이가 다를 수 있다. `emotion_context`는 같은 순서로 start, flags, cues, time, subject를 제공한다. 빈 배열은 일치 없음이고 null은 미연결이다.
- `emotion_fusion`은 candidates, matched, mixed, comparison, reasons, summary를 제공한다. `modules`의 사전은 maeum_v1, 문맥과 종합은 rules다. 자료를 쓸 수 없으면 해당 모듈은 null이며 종합 객체가 미연결 사유를 알려 준다. `emotion_classification`의 44개 점수와 21개 그룹 및 기존 판단 보류 정책은 유지한다. 모델이 없어도 사전과 문맥을 사용한다. 사전이나 규칙이 손상되면 자료를 복구한 뒤 재시작한다.
- `frontend/index.html`, `frontend/css/style.css`, `frontend/js/analysis.js`에서 기존 표현과 겹칠 때 기존 색상을 우선한다. 나머지 어휘는 녹색 밑줄, 부정은 점선으로 구분한다. 상세 내역은 접거나 스크롤할 수 있다. 서버에 사용자의 문장이나 분석을 캐시하지 않는다.

## 규칙과 비교 기준

| 단서 그룹 | 동작과 제한 |
| --- | --- |
| neg_pre, neg_post, neg_hint | 앞의 안·못, 뒤의 지 않다·못하다·말다와 일부 조사 삽입을 검사한다. 전혀·별로는 단서로만 기록한다. 명사화 뒤 아니다도 검사한다. 이중 부정, 금지, 내부 부정에 추가된 부정은 검토 대상으로 둔다. |
| boost, soft | 가까운 수식어와 기존 강조·완화를 결합한다. 같은 단서를 중복 집계하지 않는다. 전혀·별로는 감정 문맥에서 부정 단서로 우선 처리하며 원래 언어 표현 패널은 유지한다. |
| contrast, contrast_ec, coexist_ec | 접속어와 어미의 대조·병렬 단서를 양쪽에 남긴다. 접속어만으로 감정 수를 정하지 않는다. |
| time_change | 예전·어제·과거 어미, 지금·요즘 등 가까운 시점 단서를 사용한다. 날짜 계산이나 미래 예측은 하지 않는다. |
| third_party | 가족·친구 등의 명사와 주격·보조사, 전언 어미와 1인칭 단서를 검사한다. 생략된 주체를 사용자로 확정하지 않는다. |
| uncertain | 추정 부사와 것 같다, 지 모르다 등의 형태소열을 확인한다. 모든 의문문이나 반어에 적용되지 않는다. |

11개 그룹을 모두 참조한다. 형태소 분절에 따라 복합 부사나 접속어 표면형이 누락될 수 있다. 앞 수식어는 최대 5개 토큰, 뒤 단서는 최대 10개 토큰 내에서 문장·절과 다음 일치를 고려한다. 긴 종속절의 정확한 수식 범위, 인용과 경험자 추적은 미완성이다.

부정, 부정 검토, 제3자, 전언, 과거, 추측은 현재 후보에서 제외한다. 문맥 확인 태그는 주의 표시로 남긴다. 서로 다른 표현 두 개 이상에 모두 공통인 태그가 없을 때 복합 표시를 한다. 다의어 하나에 붙은 여러 태그는 복합으로 세지 않는다. 후보는 사전 순서대로 표시하고 비교가 가능한 항목의 교집합을 따로 설명한다. 모델만 예측한 경우에는 현재 감정을 확정하지 않는다. 점수 합산이나 극성 반전은 없다.

- `overlap`은 공통 후보가 하나 이상 있는 경우이며 `different`는 비교 가능한 항목에 교집합이 없는 경우다. `unmapped`는 대응표에 비교할 항목이 없는 경우다.
- `model_only`, `lexicon_only`, `insufficient`, `withheld`는 각각 모델만, 사전만, 근거 부족, 문맥상 보류다. KOTE ‘없음’은 비교할 감정에서 제외한다.
- `model_unavailable`, `lexicon_unavailable`, `context_unavailable`은 의존 자료 상태다. 복수 상태는 modules도 확인한다.

### 프로젝트 비교표

[emotion_mapping.json](../data/emotions/emotion_mapping.json)은 세부 의미가 겹치는 항목만 비교하는 프로젝트 기준이다. 공식 분류를 재정의하지 않는다. 매핑되지 않은 항목도 사전 결과에 그대로 표시한다.

| 사전 코드 | 표시명 | 비교할 KOTE 세부 레이블 |
| --- | --- | --- |
| joy | 기쁨 | 기쁨, 행복, 즐거움/신남 |
| pride | 성취감 | 뿌듯함 |
| hope | 기대 | 기대감 |
| affection | 애정 | 아껴주는 |
| gratitude | 감사 | 고마움 |
| calm | 평온 | 편안/쾌적 |
| sad | 슬픔 | 슬픔, 서러움 |
| hurt | 서운함 | 미매핑 |
| lonely | 외로움 | 미매핑 |
| anger | 분노 | 화남/분노 |
| irritation | 짜증 | 짜증 |
| anxiety | 불안 | 불안/걱정 |
| fear | 두려움 | 공포/무서움 |
| pressure | 부담 | 부담/안_내킴 |
| tired | 지침 | 힘듦/지침 |
| surprise | 놀람·당황 | 놀람, 당황/난처, 경악 |
| guilt | 후회·자책 | 죄책감 |
| shame | 부끄러움 | 부끄러움 |
| aversion | 거부감 | 역겨움/징그러움, 증오/혐오 |
| envy | 부러움·질투 | 미매핑 |
| mixed | 복잡함 | 미매핑 |
| bored | 권태 | 미매핑 |

## 재검증과 다음 작업

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node tests/browser.mjs 8003 --require-model
```

브라우저 검증은 서버 실행 중 별도 PowerShell에서 수행한다. 모델이 없는 경우 옵션을 생략한다. `tests/test_lexicon.py`, `tests/test_api.py`, `tests/test_language.py`, `tests/test_emotion.py`, `tests/browser.mjs`가 검증 위치다. [보고서](phase5-validation.md)에서 원본 모델 지표와 사전 회귀 검사를 구분한다.

다음에는 사람이 독립 작성한 문장과 주체·시제·부정 범위 정답을 먼저 확보하고 문맥 오탐을 측정하는 것이 좋다. 어휘 보강은 사전 자료, 문맥 보강은 emotion_context, 후보 비교는 emotion_fusion에 둔다. 향후 대화나 추천과 연결할 때는 서비스에서 보류와 미연결 상태를 먼저 확인한다. 현재는 개발 모드 고정 답변과 기존 테스트 결과를 유지한다. 외부 AI, 주제 분류, 추천, 임베딩, RAG는 실행하지 않는다.
