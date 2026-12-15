# 마음의 언어 | 심리테스트 7편 출처 및 콘텐츠 제작 명세 (TEST_SOURCES)

본 문서는 대학교 인공지능 언어학 기말 프로젝트 **‘마음의 언어’**에 등록되는 심리테스트 7편의 실제 최종 JSON(`tests/01_extraversion_scale.json` ~ `tests/07_forest_house.json`)을 기준으로 참고 자료, 원저자·기관, 공식 URL, 저작권 및 이용 조건, 번역·재구성 범위, AI 활용 이력을 투명하게 정리한 출처 명세서입니다.

> **작성 원칙**
> 1. 실제 제작 과정에서 참고하지 않은 문헌은 기재하지 않습니다.
> 2. 심리학 기반 활동 3편과 오락형(재미형) 창작 활동 4편을 명확히 구분합니다.
> 3. 영문 공개 척도를 직접 번역한 활동은 정식 한국어 표준화 검사와 동일한 심리측정학적 타당도가 입증되지 않았음을 밝힙니다.
> 4. AI 보조를 받아 작성한 질문·구간·결과 해석은 검증된 학술 연구 결과가 아닌 자기 탐색용 창작 문구임을 명시합니다.

---

## 1. 심리테스트 7편 출처 요약표

| 순번 | 파일명 | 테스트 ID | 테스트명 | 성격 (`nature`) | 주요 참고 자료 | 원본 문항 사용 | 직접 번역 | AI 활용 여부 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `01_extraversion_scale.json` | `extraversion_scale` | 나는 얼마나 외향적인 사람일까? | 심리학 기반 | IPIP Big-Five Factor Markers (Factor I: Extraversion, 10문항) | 사용 (10문항) | 예 (자체 번역) | 예 (번역 다듬기·구간·해석 보조) |
| 2 | `02_rainy_day_umbrella.json` | `rainy_day_umbrella` | 비 오는 날, 하나의 우산 | 오락형 | 없음 (자체 창작) | 아니오 | 아니오 | 예 (기획·문항·해석 작성 보조) |
| 3 | `03_mind_emotion_cards.json` | `mind_emotion_cards` | 지금 내 마음의 감정 카드 | 심리학 기반 | Geneva Emotion Wheel(개념 참고), Affect Labeling(2022), Emotional Granularity(2021) | 아니오 (개념만 참고) | 아니오 | 예 (카드 설명·해석 작성 보조) |
| 4 | `04_desert_companion.json` | `desert_companion` | 사막에서 마지막까지 함께할 동물 | 오락형 | 널리 알려진 사막 동물 소재 (원출처 확인 불가) | 아니오 (독립 재구성) | 아니오 | 예 (질문 구조·해석 재구성 보조) |
| 5 | `05_love_expression.json` | `love_expression` | 내가 사랑을 표현하는 방식 | 오락형 | 없음 (자체 창작) | 아니오 | 아니오 | 예 (기획·문항·해석 작성 보조) |
| 6 | `06_self_esteem_scale.json` | `self_esteem_scale` | 나는 나를 어떻게 바라보고 있을까? | 심리학 기반 | Rosenberg Self-Esteem Scale (RSES, 10문항) | 사용 (10문항) | 예 (자체 번역) | 예 (번역 다듬기·구간·해석 보조) |
| 7 | `07_forest_house.json` | `forest_house` | 숲속에서 발견한 집 | 오락형 | 없음 (자체 창작) | 아니오 | 아니오 | 예 (기획·질문·공통 해석 보조) |

---

## 2. 테스트별 상세 출처 및 제작 명세

### 2.1 나는 얼마나 외향적인 사람일까? (`extraversion_scale`)

- **파일명:** `01_extraversion_scale.json`
- **테스트명 및 ID:** 나는 얼마나 외향적인 사람일까? (`extraversion_scale`)
- **카테고리 / 유형 / 성격:** 성격 / `score` / `심리학 기반`
- **실제 참고 자료명:**
  - International Personality Item Pool (IPIP)
  - Big-Five Factor Markers — Factor I (Surgency or Extraversion) 10-item scale
- **원저자 또는 기관:** Lewis R. Goldberg / Oregon Research Institute (ORI)
- **발행 연도:** 1998년 사이트 개설 (IPIP 프로젝트 공식 웹사이트 지속 운영)
- **공식 출처 URL:**
  - IPIP 메인: `https://ipip.ori.org/`
  - Big-Five Factor Markers 문항 및 채점 키: `https://ipip.ori.org/newBigFive5broadKey.htm`
- **심리학 이론 및 연구 근거:**
  - 5요인 성격 모델(Big Five) 중 외향성(Extraversion / Surgency) 요인을 측정하는 공개 문항군입니다. IPIP 공식 페이지에는 해당 10문항 척도의 원문 내적 합치도(Cronbach's Alpha)가 `.87`로 보고되어 있습니다.
- **저작권 및 이용 조건:**
  - IPIP 공식 웹사이트(`https://ipip.ori.org/`)에 명시된 바와 같이 모든 IPIP 문항과 척도는 **퍼블릭 도메인(Public Domain)**으로 공개되어 있어 별도 허가나 비용 없이 복사, 수정, 번역, 활용할 수 있습니다.
- **원본 문항 사용 여부:** 사용 (Factor I 10-item scale의 정방향 5문항, 역채점 5문항 전체 반영)
- **직접 번역 여부:** 예 (공식 영문 10문항을 한국어 존댓말 문장으로 자체 번역함. **정식 한국어 표준화 척도와 동일한 신뢰도·타당도가 입증되지 않음**)
- **자체 제작 및 재구성 범위:**
  - 영문 문항의 일상적 한국어 번역 및 5점 리커트 선택지·직접 입력 별칭(`aliases`) 구성
  - 앱 스키마 v2 규격에 맞춘 역채점 선택지 배점(`5, 4, 3, 2, 1`) 직접 입력
  - 총점 10~50점의 3개 탐색 구간(`10~23`, `24~36`, `37~50`), 결과 해석, 핵심 키워드, 후속 질문, 추천 메타데이터(`keywords`, `emotions`, `topics`, `search_description`) 자체 작성
- **AI 활용 여부:** 예 (영문 번역 표현 다듬기, 3개 탐색 구간의 결과 해석·후속 질문 초안 작성 및 JSON 스키마 검증에 AI 보조 활용)

---

### 2.2 비 오는 날, 하나의 우산 (`rainy_day_umbrella`)

- **파일명:** `02_rainy_day_umbrella.json`
- **테스트명 및 ID:** 비 오는 날, 하나의 우산 (`rainy_day_umbrella`)
- **카테고리 / 유형 / 성격:** 인간관계 / `single_choice` / `오락형`
- **실제 참고 자료명:** 해당 없음 (프로젝트 자체 창작)
- **원저자 또는 기관:** 마음의 언어 프로젝트 팀
- **발행 연도:** 2026년
- **공식 출처 URL:** 해당 없음 (외부 원문 미사용)
- **심리학 이론 및 연구 근거:**
  - 검증된 심리측정 척도에 기반하지 않은 일상 상황 시나리오 기반 오락형 활동입니다. 우산을 함께 쓰는 가벼운 가정 상황을 통해 배려, 조율, 유연한 전환, 개인적 경계에 대한 자기 성찰 대화를 이끌어 내는 목적을 가집니다.
- **저작권 및 이용 조건:** 마음의 언어 프로젝트 교육·시연 및 자기 탐색용 자체 창작 콘텐츠입니다.
- **원본 문항 사용 여부:** 아니오
- **직접 번역 여부:** 아니오
- **자체 제작 및 재구성 범위:** 시나리오 질문 1개, 4개 선택지(`care_first`, `mutual_balance`, `flexible_pause`, `independent_boundary`), 선택지 설명·별칭, 비단정형 결과 해석 4종, 후속 질문 및 메타데이터 전체 자체 제작
- **AI 활용 여부:** 예 (시나리오 구체화, 선택지 문구 및 비단정 결과 해석 작성에 AI 보조 활용)

---

### 2.3 지금 내 마음의 감정 카드 (`mind_emotion_cards`)

- **파일명:** `03_mind_emotion_cards.json`
- **테스트명 및 ID:** 지금 내 마음의 감정 카드 (`mind_emotion_cards`)
- **카테고리 / 유형 / 성격:** 감정 / `emotion_card` / `심리학 기반`
- **실제 참고 자료명:**
  1. The Geneva Emotion Wheel (GEW) — 다중 감정 구분 개념 참고
  2. *Affect labeling: The role of timing and intensity* (PLOS ONE)
  3. *Emotional Granularity Increases With Intensive Ambulatory Assessment: Methodological and Individual Factors Influence How Much* (Frontiers in Psychology)
- **원저자 또는 기관:**
  1. Klaus R. Scherer 외 / Swiss Center for Affective Sciences (CISA), University of Geneva
  2. Einat Levy-Gigi, Simone Shamay-Tsoory (이론 배경: Matthew D. Lieberman의 정서 명명 연구)
  3. Katie Hoemann, Lisa Feldman Barrett, Karen S. Quigley
- **발행 연도:**
  1. GEW 핵심 문헌: Scherer (2005), Scherer et al. (2013)
  2. Levy-Gigi & Shamay-Tsoory (2022)
  3. Hoemann, Barrett, & Quigley (2021)
- **공식 출처 URL:**
  - Geneva Emotion Wheel 공식 페이지: `https://www.unige.ch/cisa/gew`
  - Affect Labeling 논문 (PMC): `https://pmc.ncbi.nlm.nih.gov/articles/PMC9799301/`
  - Emotional Granularity 논문 (PMC): `https://pmc.ncbi.nlm.nih.gov/articles/PMC8355493/`
- **심리학 이론 및 연구 근거:**
  - **다중 감정 인식(GEW 개념 참고):** 개인이 단일 감정이 아니라 여러 감정의 조합을 경험할 수 있다는 점에 착안하여 1~3장 복수 선택 구조를 설계했습니다.
  - **정서 명명(Affect Labeling):** 막연한 정서 경험에 구체적인 언어 라벨을 붙이는 행위가 정서 혼란을 완화하는 데 기여할 수 있다는 연구 개념을 반영했습니다.
  - **정서 세분화(Emotional Granularity):** 기분을 뭉뚱그리지 않고 구체적인 감정 단어로 구분해 인식할수록 자기 이해와 정서 조절에 도움이 된다는 이론을 바탕으로 했습니다.
- **저작권 및 이용 조건:**
  - **Geneva Emotion Wheel:** 비상업적 연구 목적에 한해 출처 인용 후 무료 사용 가능하며, 상업적 이용에는 별도 라이선스가 필요합니다(`eri@unige.ch` 문의). **본 프로젝트는 GEW의 원본 원형 도판(그림), 20개 감정군 구성, 5단계 강도 척도, 공식 지시문(.docx)을 전혀 복제·사용하지 않았으며, 다중 감정을 구분해 탐색한다는 개념만 참고했습니다.**
  - **PMC 수록 논문 2편:** Creative Commons Attribution (CC BY) 라이선스로 공개된 오픈 액세스 학술 논문이며, 본문 복제 없이 핵심 개념만 참고·인용했습니다.
- **원본 문항 사용 여부:** 아니오 (GEW 원본 그림·척도 및 논문 실험 자극 미사용, 개념만 참고)
- **직접 번역 여부:** 아니오 (마음의 언어 프로젝트 자체 한국어 감정 어휘 사전 22종 표시명 중 8종 선정)
- **자체 제작 및 재구성 범위:** 자체 감정 사전 22종 중 8개 핵심 감정(`기쁨`, `평온`, `기대`, `슬픔`, `불안`, `부담`, `지침`, `복잡함`) 선정, 각 카드 설명·별칭, 1~3장 복수 선택 규칙, 8개 감정별 자기 탐색 해석 문구 및 공통 후속 질문 자체 제작
- **AI 활용 여부:** 예 (8개 감정 카드 설명·별칭 및 자기 탐색용 해석 문구 작성에 AI 보조 활용)

---

### 2.4 사막에서 마지막까지 함께할 동물 (`desert_companion`)

- **파일명:** `04_desert_companion.json`
- **테스트명 및 ID:** 사막에서 마지막까지 함께할 동물 (`desert_companion`)
- **카테고리 / 유형 / 성격:** 가치관 / `image_choice` / `오락형`
- **실제 참고 자료명:** 널리 알려진 ‘사막 동물 심리테스트’ 대중 소재 (**원출처 및 원저자 확인 불가**)
- **원저자 또는 기관:** 원출처 확인 불가 / 최종 콘텐츠 독립 재구성: 마음의 언어 프로젝트 팀
- **발행 연도:** 원소재 연도 확인 불가 / 재구성본 2026년
- **공식 출처 URL:** 확인 불가 (원출처 미상으로 특정 URL 미기재)
- **심리학 이론 및 연구 근거:**
  - 과학적으로 검증된 심리학 이론이나 측정 도구가 아닌 대중적 은유·상징 기반 오락형 활동입니다. 5종 동물 상징(사자·말·소·양·원숭이)을 계기로 현재 자신의 삶의 우선순위와 가치관을 가볍게 돌아보도록 설계했습니다.
- **저작권 및 이용 조건:** 원출처를 특정할 수 없는 대중 소재이므로 기존 시중 테스트의 문장이나 해석을 인용·복제하지 않고, 진행 방식과 질문·결과 문구 전체를 독립적으로 새로 작성했습니다.
- **원본 문항 사용 여부:** 아니오 (기존의 5마리 순위 나열·버리는 순서 방식을 쓰지 않고, 최종 1마리 선택 방식으로 변경)
- **직접 번역 여부:** 아니오
- **자체 제작 및 재구성 범위:** 최종 동반 동물 1마리 선택 질문, 5개 선택지 설명·별칭, 5종 동물별 비단정형 결과 해석·키워드·후속 질문 및 이미지 파일 경로(`lion.png`, `horse.png`, `cow.png`, `sheep.png`, `monkey.png`) 설계 전체 자체 재구성
- **AI 활용 여부:** 예 (질문 구조 재설계, 5종 결과 해석 작성에 AI 보조 활용; 동물 일러스트 5종 역시 별도 AI 이미지 생성 예정)

---

### 2.5 내가 사랑을 표현하는 방식 (`love_expression`)

- **파일명:** `05_love_expression.json`
- **테스트명 및 ID:** 내가 사랑을 표현하는 방식 (`love_expression`)
- **카테고리 / 유형 / 성격:** 연애 / `single_choice` / `오락형`
- **실제 참고 자료명:** 해당 없음 (프로젝트 자체 창작)
- **원저자 또는 기관:** 마음의 언어 프로젝트 팀
- **발행 연도:** 2026년
- **공식 출처 URL:** 해당 없음 (외부 원문 미사용)
- **심리학 이론 및 연구 근거:**
  - 특정 학술 척도나 상업 도서 문항을 사용하지 않은 일상 상황 기반 오락형 활동입니다. 지친 연인이나 소중한 사람에게 마음을 전하는 4가지 일상 행동(언어적 응원, 세심한 챙김, 집중하는 시간, 가까운 온기)을 통해 관계 속 표현 방식을 가볍게 탐색합니다.
- **저작권 및 이용 조건:** 마음의 언어 프로젝트 교육·시연 및 자기 탐색용 자체 창작 콘텐츠입니다.
- **원본 문항 사용 여부:** 아니오
- **직접 번역 여부:** 아니오
- **자체 제작 및 재구성 범위:** 연애 상황 질문 1개, 4개 선택지(`warm_words`, `thoughtful_care`, `focused_time`, `gentle_warmth`), 선택지 설명·별칭, 비단정형 결과 해석 4종, 후속 질문 및 추천 메타데이터 전체 자체 제작
- **AI 활용 여부:** 예 (상황 설정, 선택지 문구 및 비단정 결과 해석 작성에 AI 보조 활용)

---

### 2.6 나는 나를 어떻게 바라보고 있을까? (`self_esteem_scale`)

- **파일명:** `06_self_esteem_scale.json`
- **테스트명 및 ID:** 나는 나를 어떻게 바라보고 있을까? (`self_esteem_scale`)
- **카테고리 / 유형 / 성격:** 자아 탐색 / `score` / `심리학 기반`
- **실제 참고 자료명:** Rosenberg Self-Esteem Scale (RSES), *Society and the Adolescent Self-Image*
- **원저자 또는 기관:** Morris Rosenberg / University of Maryland, Department of Sociology (공식 안내 기관)
- **발행 연도:** 1965년 (원저 초판 출간)
- **공식 출처 URL:** `https://socy.umd.edu/about-us/rosenberg-self-esteem-scale`
- **심리학 이론 및 연구 근거:**
  - 개인이 자기 자신에 대해 가지는 전반적인 긍정·부정 평가(전반적 자아존중감, Global Self-Esteem)를 측정하기 위해 Morris Rosenberg가 개발한 10문항 4점 리커트 척도입니다. 긍정 진술 5문항과 부정 진술(역채점) 5문항으로 균형 있게 구성됩니다.
- **저작권 및 이용 조건:**
  - University of Maryland 사회학과 공식 안내 페이지 확인 결과, Rosenberg Self-Esteem Scale은 **퍼블릭 도메인(Public Domain)**으로 공개되어 있어 별도의 사전 허가 없이 번역·수정·활용할 수 있습니다.
- **원본 문항 사용 여부:** 사용 (RSES 10문항 정방향 5문항, 역채점 5문항 전체 반영)
- **직접 번역 여부:** 예 (공식 영문 10문항을 부드러운 한국어 존댓말로 자체 번역함. **정식 한국어 표준화 척도와 동일한 신뢰도·타당도가 입증되지 않음**)
- **자체 제작 및 재구성 범위:**
  - 영문 10문항 한국어 자체 번역 및 4점 리커트 선택지·직접 입력 별칭 구성
  - 0~3점 채점 기준 및 5개 역채점 문항(`q02`, `q05`, `q06`, `q08`, `q09`)의 선택지 배점(`3, 2, 1, 0`) 직접 구현
  - 총점 0~30점의 3개 자기 탐색 구간(`0~14`, `15~23`, `24~30`), 비임상 결과 해석, 핵심 키워드, 후속 질문, 추천 메타데이터 자체 작성
- **AI 활용 여부:** 예 (영문 번역 문장 다듬기, 3개 탐색 구간 해석·후속 질문 초안 작성 및 스키마 검증에 AI 보조 활용)

---

### 2.7 숲속에서 발견한 집 (`forest_house`)

- **파일명:** `07_forest_house.json`
- **테스트명 및 ID:** 숲속에서 발견한 집 (`forest_house`)
- **카테고리 / 유형 / 성격:** 상상·재미 / `free_text` / `오락형`
- **실제 참고 자료명:** 해당 없음 (프로젝트 자체 창작; 기존 개발 샘플 `woodland_house.json`의 자유 응답형 구조를 참고하되 별도 ID와 질문·공통 해석으로 새로 제작)
- **원저자 또는 기관:** 마음의 언어 프로젝트 팀
- **발행 연도:** 2026년
- **공식 출처 URL:** 해당 없음 (외부 원문 미사용)
- **심리학 이론 및 연구 근거:**
  - 투사적 심리검사(예: HTP 등)나 임상 평가 도구가 아닌 자유 연상 글쓰기 기반 오락형 활동입니다. 3단계 연속 질문(`outside` → `inside` → `moment`)에 사용자가 직접 장면을 서술하며 현재 마음속 휴식 욕구와 기분을 돌아보도록 구성했습니다.
- **저작권 및 이용 조건:** 마음의 언어 프로젝트 교육·시연 및 향후 대화형 개인화 응답 연계를 위한 자체 창작 콘텐츠입니다.
- **원본 문항 사용 여부:** 아니오
- **직접 번역 여부:** 아니오
- **자체 제작 및 재구성 범위:** 3개 자유 응답 문항, 공통 결과 1개(`story`), 후속 질문 및 추천 메타데이터 전체 자체 작성
- **AI 활용 여부:** 예 (질문 흐름 구성 및 공통 안내·해석 문구 작성에 AI 보조 활용)

---

## 3. 참고 출처 검증 상태 정리

| 출처 | URL | 확인 내용 | 비고 |
| --- | --- | --- | --- |
| IPIP 메인 | `https://ipip.ori.org/` | 퍼블릭 도메인(복사·수정·번역·무상 사용 허용), Lewis R. Goldberg / ORI 운영 확인 | 접속 확인 완료 |
| IPIP Big Five 채점 키 | `https://ipip.ori.org/newBigFive5broadKey.htm` | Factor I(Extraversion) 10문항 원문, `+ keyed` 5문항 / `– keyed` 5문항, Alpha = .87 확인 | 접속 확인 완료 |
| Rosenberg Self-Esteem Scale | `https://socy.umd.edu/about-us/rosenberg-self-esteem-scale` | University of Maryland 사회학과 공식 안내에서 퍼블릭 도메인 및 번역·수정 허용 여부 확인 | 프로젝트 팀 직접 열람 확인 반영 |
| Geneva Emotion Wheel | `https://www.unige.ch/cisa/gew` | CISA(University of Geneva), 비상업적 연구 무료(인용 필수), 상업적 이용 라이선스 필요 확인 | 접속 확인 완료 (원본 미사용, 개념만 참고) |
| Affect Labeling (2022) | `https://pmc.ncbi.nlm.nih.gov/articles/PMC9799301/` | Einat Levy-Gigi, Simone Shamay-Tsoory (2022), PLOS ONE, CC BY 확인 | 접속 확인 완료 |
| Emotional Granularity (2021) | `https://pmc.ncbi.nlm.nih.gov/articles/PMC8355493/` | Katie Hoemann, Lisa Feldman Barrett, Karen S. Quigley (2021), Frontiers in Psychology, CC BY 확인 | 접속 확인 완료 |
