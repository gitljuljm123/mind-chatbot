# 마음의 언어 | RAG용 심리학 참고 자료 출처 및 재구성 명세

본 문서는 대학교 인공지능 언어학 기말 프로젝트 **‘마음의 언어’**의 RAG(Retrieval-Augmented Generation) 검색용 심리학 지식 자료(`psychology_knowledge.json`, 총 36편)에 사용된 모든 공식 참고 문헌, 실제 저자와 이론가의 구분, 이용 조건, 독자적 재구성 방식, 활용 목적 및 한계를 기록한 명세서입니다.

---

## 1. 자료 제작 원칙 및 AI 생성 자료와 실제 문헌의 구분

1. **실제 문헌과 AI 재구성 자료의 명확한 구분**
   * `psychology_knowledge.json`의 모든 항목은 아래 2절에 명시된 **실제 학술 문헌 및 공식 기관 자료**에서 확인되는 심리학 핵심 개념만을 바탕으로 작성했습니다.
   * 원문의 문장, 사례, 번역문을 복제하지 않고, 일상 대화 및 자기 탐색 챗봇의 문맥에 맞게 한국어로 **독립 요약·재구성**했습니다.
   * 각 항목의 `user_utterance_example`, `chatbot_response_example`, `follow_up_questions`, `expressions_to_avoid`는 실제 내담자의 상담 기록이나 개인정보가 전혀 포함되지 않은 **이론 기반 창작 예시**이며, 모든 객체에 `"is_synthetic_example": true`를 명시했습니다.
2. **이론가(`theory_originators`)와 실제 참고 문헌 저자(`author_or_institution`) 분리**
   * 심리학 이론을 창시하거나 발전시킨 이론가(예: Carl R. Rogers, Aaron T. Beck)와 실제로 열람·참고한 문헌의 저자(예: Lucy Yao & Rian Kabir, Suma P. Chand 외)를 별도 필드로 구분하여 관리했습니다.
3. **저작권 및 이용 조건 준수**
   * 접속 가능한 공개 문헌이라도 CC BY-NC-ND 4.0, 출판사 저작권 보호(Elsevier, Karger, APA 등), 또는 라이선스 미표기 문헌은 자유 복제·변형 재배포가 제한됩니다.
   * 따라서 모든 자료는 라이선스 유형과 무관하게 **원문 복제를 일절 배제하고 핵심 개념만 독자적으로 요약**하는 방식으로 제작했습니다.

---

## 2. 참고 문헌 목록 (총 15편)

| 번호 | 분야 | 실제 저자 / 기관 | 관련 이론가 | 발행 연도 | 원문 제목 | 공식 URL | 이용 조건 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | 인간중심 상담 | Lucy Yao; Rian Kabir (StatPearls Publishing / NCBI Bookshelf) | Carl R. Rogers | 2023 | Person-Centered Therapy (Rogerian Therapy) | https://www.ncbi.nlm.nih.gov/books/NBK589708/ | CC BY-NC-ND 4.0 (원문 변형·상업적 재배포 제한) |
| R02 | 인지행동치료 기초 | Suma P. Chand; Daniel P. Kuckel; Martin R. Huecker (StatPearls Publishing / NCBI Bookshelf) | Aaron T. Beck | 2023 | Cognitive Behavior Therapy | https://www.ncbi.nlm.nih.gov/books/NBK470241/ | CC BY-NC-ND 4.0 (원문 변형·상업적 재배포 제한) |
| R03 | 인지행동치료 기초 | Judith S. Beck; Sarah Fleming (Clinical Psychology in Europe) | Aaron T. Beck, Judith S. Beck | 2021 | A Brief History of Aaron T. Beck, MD, and Cognitive Behavior Therapy | https://pmc.ncbi.nlm.nih.gov/articles/PMC9667129/ | CC BY 4.0 (출처 표기 시 이용 가능) |
| R04 | 해결중심 접근 | Russell Searight (Frontiers in Psychology) | Steve de Shazer, Insoo Kim Berg | 2010 | “Suppose that Tonight, While You're Asleep, a Miracle Happens:” Pragmatic Solution-Focused Therapy for Substance Abuse | https://pmc.ncbi.nlm.nih.gov/articles/PMC3125538/ | Open-Access (Frontiers Research Foundation, 출처 표기 시 이용 가능) |
| R05 | 해결중심 접근 | Gen Takagi; Kazuma Sakamoto; Naoto Nihonmatsu; Miki Hagidai (PLoS One) | Steve de Shazer, Insoo Kim Berg | 2022 | The impact of clarifying the long-term solution picture through solution-focused interventions on positive attitude towards life | https://pmc.ncbi.nlm.nih.gov/articles/PMC9106178/ | CC BY (출처 표기 시 이용 가능) |
| R06 | 동기강화면담 | Substance Abuse and Mental Health Services Administration (SAMHSA, US) | William R. Miller, Stephen Rollnick | 2019 | Chapter 3—Motivational Interviewing as a Counseling Style (TIP 35: Enhancing Motivation for Change in Substance Use Disorder Treatment) | https://www.ncbi.nlm.nih.gov/books/NBK571068/ | 미국 연방기관 공개 간행물 (세부 재배포 라이선스 미표기·확인 불가) |
| R07 | 동기강화면담 | Rachel L. Emery; Matt Wimmer (StatPearls Publishing / NCBI Bookshelf) | William R. Miller, Stephen Rollnick | 2023 | Motivational Interviewing | https://www.ncbi.nlm.nih.gov/books/NBK589705/ | CC BY-NC-ND 4.0 (원문 변형·상업적 재배포 제한) |
| R08 | 소크라테스식 질문 | Justin D. Braun; Daniel R. Strunk; Katherine E. Sasso; Andrew A. Cooper (Behaviour Research and Therapy) | Aaron T. Beck, Christine A. Padesky, James C. Overholser | 2015 | Therapist Use of Socratic Questioning Predicts Session-to-Session Symptom Change in Cognitive Therapy for Depression | https://pmc.ncbi.nlm.nih.gov/articles/PMC4449800/ | © 2015 Elsevier Ltd. (저작권 보호 문헌, PMC 열람용 원고, 자유 재배포 불가) |
| R09 | 소크라테스식 질문 | Kazuhiro Shidara; Hiroki Tanaka; Hiroyoshi Adachi; Daisuke Kanayama; Takashi Kudo; Satoshi Nakamura (JMIR Formative Research) | Aaron T. Beck, Christine A. Padesky | 2024 | Adapting the Number of Questions Based on Detected Psychological Distress for Cognitive Behavioral Therapy With an Embodied Conversational Agent: Comparative Study | https://pmc.ncbi.nlm.nih.gov/articles/PMC10979340/ | CC BY 4.0 (출처 표기 시 이용 가능) |
| R10 | 감정 인식 및 자기 탐색 | Einat Levy-Gigi; Simone Shamay-Tsoory (PLoS One) | Matthew D. Lieberman, James J. Gross | 2022 | Affect labeling: The role of timing and intensity | https://pmc.ncbi.nlm.nih.gov/articles/PMC9799301/ | CC BY (출처 표기 시 이용 가능) |
| R11 | 감정 인식 및 자기 탐색 | Katie Hoemann; Lisa Feldman Barrett; Karen S. Quigley (Frontiers in Psychology) | Lisa Feldman Barrett | 2021 | Emotional Granularity Increases With Intensive Ambulatory Assessment: Methodological and Individual Factors Influence How Much | https://pmc.ncbi.nlm.nih.gov/articles/PMC8355493/ | CC BY (출처 표기 시 이용 가능) |
| R12 | 감정 인식 및 자기 탐색 | Samuel Meyers; Danfei Hu; Maya Tamir (Affective Science) | James J. Gross | 2025 | Cognitive Reappraisal is More Effective for Regulating Emotions than Moods | https://pmc.ncbi.nlm.nih.gov/articles/PMC12579643/ | CC BY 4.0 (출처 표기 시 이용 가능) |
| R13 | 감정 인식 및 자기 탐색 | Allison S. Troy; Anna Brunner; Amanda J. Shallcross; Rachel Friedman; Markera C. Jones (Emotion) | James J. Gross, Zindel V. Segal | 2018 | Cognitive Reappraisal and Acceptance: Effects on Emotion, Physiology, and Perceived Cognitive Costs | https://pmc.ncbi.nlm.nih.gov/articles/PMC6188704/ | PMC Author Manuscript (APA Emotion 저작권 보호 문헌, 세부 재배포 조건 확인 불가) |
| R14 | 감정 인식 및 자기 탐색 | Kristin D. Neff (Human Development) | Kristin D. Neff | 2009 | The Role of Self-Compassion in Development: A Healthier Way to Relate to Oneself | https://pmc.ncbi.nlm.nih.gov/articles/PMC2790748/ | © 2009 S. Karger AG, Basel (저작권 보호 문헌, 자유 재배포 불가) |
| R15 | 감정 인식 및 자기 탐색 | Leslie S. Greenberg (American Psychological Association) | Leslie S. Greenberg | 2016 | Emotion-Focused Therapy, Revised Edition | https://www.apa.org/pubs/books/4317434 | © American Psychological Association (도서 소개 페이지 개요만 참고, 도서 본문 저작권 보호) |

---

## 3. 자료별 출처 매핑 (36편)

| 분야 | 고유 ID | 기법 또는 개념 이름 | 참고 문헌 |
| --- | --- | --- | --- |
| 인간중심 상담 | `pct_empathic_reflection` | 공감적 반영 (Empathic Reflection) | R01 |
| 인간중심 상담 | `pct_unconditional_regard` | 비판단적 수용과 존중 (Unconditional Positive Regard) | R01 |
| 인간중심 상담 | `pct_congruence` | 진솔하고 꾸밈없는 대화 태도 (Congruence) | R01 |
| 인간중심 상담 | `pct_self_incongruence` | 기대하는 모습과 실제 경험 사이의 간극 살피기 (Self-Incongruence) | R01 |
| 인간중심 상담 | `pct_actualizing_tendency` | 내적 자율성과 성장 가능성 지지하기 (Actualizing Tendency) | R01 |
| 인간중심 상담 | `pct_internal_frame` | 사용자의 시선에서 경험 이해하기 (Internal Frame of Reference) | R01 |
| 인지행동치료의 기초 개념 | `cbt_cognitive_triangle` | 상황-생각-감정-행동의 연결 살펴보기 (Cognitive Model) | R02 |
| 인지행동치료의 기초 개념 | `cbt_automatic_thoughts` | 자동적 사고 알아차리기 (Identifying Automatic Thoughts) | R02 |
| 인지행동치료의 기초 개념 | `cbt_all_or_nothing` | 이분법적 사고 살피기 (Examining Dichotomous Thinking) | R02 |
| 인지행동치료의 기초 개념 | `cbt_catastrophizing` | 파국화 생각과 현실적 가능성 살펴보기 (Decatastrophizing) | R02 |
| 인지행동치료의 기초 개념 | `cbt_balanced_thinking` | 균형 잡힌 대안적 시각 만들기 (Developing Balanced Thoughts) | R03 |
| 인지행동치료의 기초 개념 | `cbt_graded_task` | 부담스러운 일의 작은 단계 나누기 (Graded Task Assignment) | R03 |
| 해결중심 접근 | `sfbt_exception_question` | 예외 질문: 덜 힘들었던 순간 찾기 (Exception Questions) | R05 |
| 해결중심 접근 | `sfbt_miracle_question` | 기적 질문: 바라는 일상의 모습 그려보기 (Miracle Question) | R04 |
| 해결중심 접근 | `sfbt_scaling_question` | 척도 질문: 현재 위치와 한 걸음 변화 살피기 (Scaling Questions) | R05 |
| 해결중심 접근 | `sfbt_coping_question` | 대처 질문: 버텨온 힘과 자원 확인하기 (Coping Questions) | R04 |
| 해결중심 접근 | `sfbt_small_steps` | 작고 구체적인 긍정 목표 정하기 (Small, Concrete Goal Setting) | R05 |
| 해결중심 접근 | `sfbt_relationship_question` | 관계 질문: 가까운 사람의 시선으로 단서 찾기 (Relationship Questions) | R04 |
| 동기강화면담 | `mi_ambivalence` | 양가감정 탐색하기 (Exploring Ambivalence) | R06 |
| 동기강화면담 | `mi_open_questions` | 열린 질문으로 생각 확장하기 (Open-Ended Questions) | R07 |
| 동기강화면담 | `mi_affirmations` | 강점과 시도에 대한 진정성 있는 인정 (Affirmations) | R06 |
| 동기강화면담 | `mi_reflective_listening` | 이면의 마음을 함께 짚는 반영 경청 (Reflective Listening) | R07 |
| 동기강화면담 | `mi_change_talk` | 내면의 변화 동기 이끌어내기 (Evoking Change Talk) | R06 |
| 동기강화면담 | `mi_autonomy_support` | 자율성 존중과 제안 전 의향 묻기 (Supporting Autonomy) | R07 |
| 소크라테스식 질문 | `sq_guided_discovery` | 안내된 발견과 협력적 호기심 (Guided Discovery) | R08 |
| 소크라테스식 질문 | `sq_evidence_testing` | 생각의 근거와 반대 사례 살피기 (Examining Evidence) | R08 |
| 소크라테스식 질문 | `sq_alternative_explanations` | 다른 가능성과 대안적 해석 떠올리기 (Alternative Explanations) | R08 |
| 소크라테스식 질문 | `sq_decentering_friend` | 소중한 친구의 시선으로 관점 바꾸기 (Friend Perspective) | R08 |
| 소크라테스식 질문 | `sq_assumption_clarification` | 숨겨진 기준과 당위 살피기 (Clarifying Assumptions) | R09 |
| 소크라테스식 질문 | `sq_distress_pacing` | 정서적 부담에 맞춘 질문 속도 조절 (Pacing Questions to Distress) | R09 |
| 감정 인식 및 자기 탐색 | `er_affect_labeling` | 정서 명명하기: 감정에 이름 붙이기 (Affect Labeling) | R10 |
| 감정 인식 및 자기 탐색 | `er_emotional_granularity` | 정서 세분화: 뭉뚱그린 감정 나누어 보기 (Emotional Granularity) | R11 |
| 감정 인식 및 자기 탐색 | `er_cognitive_reappraisal` | 인지적 재평가: 상황의 의미 다시 바라보기 (Cognitive Reappraisal) | R12 |
| 감정 인식 및 자기 탐색 | `er_nonjudgmental_acceptance` | 비판단적 정서 수용: 감정을 억누르지 않고 머물기 (Emotional Acceptance) | R13 |
| 감정 인식 및 자기 탐색 | `er_self_compassion` | 자기연민: 자책 대신 따뜻한 시선 건네기 (Self-Compassion) | R14 |
| 감정 인식 및 자기 탐색 | `er_emotion_needs` | 감정이 알려주는 핵심 욕구 이해하기 (Exploring Emotional Needs) | R15 |

---

## 4. 이론의 활용 목적 및 RAG 검색 적용 방식

* **임베딩 모델:** `intfloat/multilingual-e5-small` (384차원 문장 임베딩 + 코사인 유사도)
* **활용 목적:** 일상 대화 50%, 심리테스트 50%로 구성된 자기 탐색 챗봇에서 사용자의 발화와 의미적으로 유사한 심리학 대화 원리를 검색하고, LLM(GPT)이 이를 참고하여 자연스럽고 안전한 한국어 존댓말 응답을 생성하도록 보조합니다.
* **검색 문서 구성:** 프로그램 측에서 `passage: ` 접두사를 붙여 `concept_name`, `search_description`, `keywords`, `related_emotions`, `related_topics` 등을 조합해 색인하고, 사용자 입력에는 `query: ` 접두사를 붙여 검색합니다.

---

## 5. 한계 및 주의사항

1. **비의료·비진단 목적:** 본 자료는 일상적인 감정 탐색과 자기 이해를 돕기 위한 교육·프로젝트용 참고 자료이며, 정신질환의 진단, 의학적 판단, 전문 심리치료를 대체할 수 없습니다.
2. **기법의 기계적 적용 금지:** 모든 일상 대화에 심리 기법을 억지로 적용하지 않으며, 사용자가 단순히 가볍게 이야기를 나누거나 쉬고 싶을 때는 공감과 수용만으로도 대화를 마무리합니다.
3. **위기 상황 대응 한계:** 자해·자살 위험 등 심각한 위기 신호가 감지되는 경우에는 본 RAG 자료 기반의 일반 대화를 중단하고 전문 상담 기관이나 응급 안내로 연결하는 별도의 안전 장치가 필요합니다.
4. **원문 근거 범위:** 임상 영역(예: 물질사용장애 대상 MI·SFBT 문헌)에서 연구된 이론을 일상 대화 맥락으로 축소·재구성했으므로, 임상적 효능을 그대로 보장하지 않습니다.