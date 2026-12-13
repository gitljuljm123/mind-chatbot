# 심리테스트 JSON 작성 안내

현재 규격은 `schema_version` 2입니다. 예시 콘텐츠와 그림은 시스템 동작 검증용입니다. 실제 검사 도구의 문항이나 해석을 사용하려면 출처, 저작권 및 사용 허가를 먼저 확인하세요.

## 새 테스트 등록

1. 원하는 유형의 예제 하나를 `data/tests/` 안에 다른 파일명으로 복사합니다. 파일 하나에 JSON 객체 하나를 UTF-8로 저장합니다. 주석, 같은 객체 안의 중복 키, 마지막 쉼표는 허용하지 않습니다.
2. `id`를 고유한 값으로 바꾸고 제목, 소개, 문항, 결과를 수정합니다. 복사한 `related_ids`에 자신이나 존재하지 않는 테스트가 남지 않도록 확인합니다.
3. 아래 명령을 프로젝트 루트의 PowerShell에서 실행합니다. 오류가 나면 출력된 파일명과 필드 위치를 확인하세요.
4. 서버를 다시 시작하고 페이지를 새로고침합니다. 목록의 순서는 파일명 기준이며, 테스트 간 연결은 파일명과 관계없이 내부 ID를 사용합니다.

```powershell
.\.venv\Scripts\python.exe -c "from backend.services.test_catalog import load_tests; print(list(load_tests()))"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

한 파일이 잘못되면 불완전한 점수표나 잘못된 연결이 사용자에게 제공되지 않도록 테스트 API에서 503을 반환합니다. 일반 대화는 계속 사용할 수 있습니다.

## 그대로 등록할 수 있는 예시

`data/tests/quiet_time.json`으로 저장할 수 있는 예시입니다. 같은 필드를 반복해서 넣거나 사용하지 않는 선택 필드를 빈 문자열로 채우지 마세요.

```json
{
  "schema_version": 2,
  "id": "quiet_time",
  "title": "조용한 오후 보내기",
  "intro": "잠시 쉬는 동안 가장 마음이 가는 활동을 골라 보세요.",
  "category": "가치관",
  "type": "single_choice",
  "nature": "오락형",
  "minutes": 1,
  "image": "meadow.svg",
  "keywords": ["오후", "여가"],
  "emotions": ["평온"],
  "topics": ["취미"],
  "search_description": "조용한 오후에 혼자 하고 싶은 일을 상상해 봅니다.",
  "questions": [
    {
      "id": "activity",
      "text": "창가에 앉아 무엇을 하고 싶으세요?",
      "choices": [
        {"text": "독서", "aliases": ["책 읽기"], "result_id": "book"},
        {"text": "그림 그리기", "aliases": ["그림"], "result_id": "art"}
      ]
    }
  ],
  "results": {
    "book": {
      "title": "책 속으로 떠나는 오후",
      "keywords": ["몰입", "이야기"],
      "description": "책을 펼치는 시간을 고르셨어요. 오늘 읽고 싶은 이야기를 떠올려 보세요.",
      "image": "meadow.svg",
      "follow_up": "어떤 이야기의 첫 장을 열어 보고 싶으세요?"
    },
    "art": {
      "title": "색을 고르는 오후",
      "keywords": ["표현"],
      "description": "그림을 그리는 시간을 고르셨어요. 창밖에서 마음에 드는 색을 하나 찾아보세요."
    }
  },
  "follow_up": "어떤 분위기에서 이 시간을 보내고 싶으세요?",
  "related_ids": ["free_hour"],
  "sources": ["수업용 자체 작성 예시"],
  "usage": "개발 시연용",
  "notice": "자기 탐색을 위한 활동으로 의료 진단에 사용할 수 없어요."
}
```

## 공통 규칙

| 필드 | 작성 방법 |
| --- | --- |
| `schema_version` | 필수. 숫자 2 |
| `id` | 필수. 테스트 전체에서 고유. 소문자 영문으로 시작하고 소문자 영문, 숫자, 밑줄, 하이픈으로 1~64자 |
| `title`, `intro` | 필수. 목록 제목과 소개 카드의 문구 |
| `category` | 필수. 성격, 인간관계, 감정, 가치관, 연애, 자아 탐색, 상상·재미 중 하나 |
| `type` | 필수. 아래 다섯 가지 진행 방식 중 하나. 카테고리와 독립 |
| `nature` | 필수. 오락형 또는 심리학 기반. 분류만으로 검증이나 진단 효력을 보장하지 않음 |
| `minutes` | 필수. 양의 정수로 적는 예상 소요 시간 |
| `questions` | 필수. 표시 순서대로 문항 객체를 담는 배열 |
| `results` | 필수. 결과 ID를 키로 하는 객체. 모든 매핑은 유효해야 하며 사용하지 않는 결과는 제거 |
| `ranges` | 점수형만 필수. 구간과 결과 ID의 배열 |
| `image` | 선택. 소개와 결과의 기본 대표 이미지 |
| `keywords`, `emotions`, `topics` | 선택. 추천 키워드, 관련 감정, 관련 주제의 문자열 배열 |
| `search_description` | 선택. 향후 의미 검색에 사용할 설명. 현재 검색이나 분석에는 쓰이지 않음 |
| `follow_up`, `related_ids` | 선택. 기본 후속 질문과 관련 테스트 ID 배열 |
| `sources`, `usage`, `notice` | 선택. 자료명·저자·주소 등을 적은 문자열 배열, 사용 조건, 주의 문구. 안내에는 자기 탐색 목적과 비진단 범위를 명시 |

문항에는 테스트 안에서 고유한 `id`와 질문 `text`가 필요합니다. 문항과 결과 ID에도 테스트 ID와 같은 표기 규칙을 적용합니다. 선택형 문항의 `choices`에는 `text`가 서로 다른 선택지를 최소 두 개 넣습니다. 화면에 표시되는 번호는 배열의 첫 항목부터 1, 2, 3 순서로 매깁니다. 선택지에 설명 `description`, 그림 `image`, 별칭 배열 `aliases`를 추가할 수 있습니다.

경로는 `frontend/assets/images/`를 기준으로 작성합니다. 예를 들어 `scenes/sea.svg`를 지정하면 `frontend/assets/images/scenes/sea.svg`를 읽습니다. 폴더명과 파일명에는 영문, 숫자, 밑줄, 하이픈을 사용합니다. 확장자는 소문자 `svg`, `png`, `webp`, `jpg`, `jpeg`, `avif`를 지원합니다. 외부 URL, 절대 경로, 상위 폴더 참조는 거부합니다. 이미지가 없어도 구별할 수 있는 문구를 적어 주세요.

각 결과에 `title`, `description`을 반드시 넣습니다. `keywords`, `image`, `follow_up`, `related_ids`는 선택입니다. 해석은 최종 콘텐츠 기준 300~500자 정도를 권장하며 빈 줄은 `\n\n`으로 표현합니다. 결과별 후속 질문이 공통 질문보다 우선합니다. 관련 링크는 결과별 목록과 공통 목록의 순서로 합치고 중복을 제거합니다. 관련 ID는 실제로 등록된 다른 테스트를 가리켜야 합니다.

## 유형별 차이

### 단일 선택형 `single_choice`

[free_hour.json](../data/tests/free_hour.json)처럼 문항 한 개와 선택지별 `result_id`를 작성합니다. 여러 선택지가 같은 결과를 가리킬 수 있습니다. 상황 선택형도 이 구조를 씁니다.

기존 버전 1의 `situation`은 `single_choice`로 바꾸고, 기존 `question`을 `questions[0].text`에, `choices`를 `questions[0].choices`에 옮깁니다. 문항 ID와 공통 필수 메타데이터를 추가하고 버전을 2로 변경합니다. 기존 `free_hour`와 결과 ID는 유지했습니다. 로더는 이관된 버전 2만 받습니다.

### 그림 선택형 `image_choice`

[landscape.json](../data/tests/landscape.json)처럼 한 문항에서 그림 한 장을 고릅니다. 선택지마다 `image`, `description`을 넣어 장면을 구분합니다. 경로를 생략하거나 파일을 읽지 못하면 임시 대체 표시와 선택지 문구를 보여 줍니다. 매핑은 단일 선택형과 같습니다.

### 점수형 `score`

[rest_habits.json](../data/tests/rest_habits.json)은 문항별 선택지 수가 3개, 2개, 4개입니다. 각 선택지에 정수 `score`를 넣으며 `result_id`는 구간에만 씁니다. 음수와 0도 가능합니다. 총점 최솟값은 각 문항에서 가장 작은 점수의 합이고 총점 최댓값은 각 문항에서 가장 큰 점수의 합입니다.

아래 예제는 총점 0~6점을 처리합니다. 양 끝을 포함하며 최저점부터 최고점까지 오름차순으로 빈틈과 중복 없이 작성합니다. 선택지 점수를 바꾸면 구간도 확인하세요.

```json
[
  {"min": 0, "max": 1, "result_id": "start"},
  {"min": 2, "max": 4, "result_id": "pause"},
  {"min": 5, "max": 6, "result_id": "regular"}
]
```

### 감정 카드형 `emotion_card`

[today_cards.json](../data/tests/today_cards.json)처럼 한 문항에 `min_select`와 `max_select`를 설정합니다. 기본값은 둘 다 1입니다. 두 값은 1 이상인 정수이며 최소값은 최대값 이하, 최대값은 카드 개수 이하여야 합니다. 각 카드에 `result_id`를 적습니다. 선택 순서대로 결과를 표시하며 같은 결과는 한 번만 표시합니다. 여러 결과에 후속 질문이 있으면 첫 번째 질문을 사용합니다.

### 자유 응답형 `free_text`

[woodland_house.json](../data/tests/woodland_house.json)처럼 문항마다 `id`와 `text`만 넣습니다. 각 답변은 공백을 제외한 빈 문장이 될 수 없으며 앞뒤 공백을 제거한 후 2,000자까지 가능합니다. `results`에는 공통 마무리 결과 하나만 작성합니다. 입력 문장은 그대로 모아 표시합니다. 성격 추정이나 AI 분석을 수행한 것처럼 설명하지 마세요.

## 선택 인식과 작성 팁

- `aliases`에는 사람들이 실제로 입력할 만한 짧은 표현을 적습니다. 서로 다른 선택지에 같은 별칭을 붙이면 그 표현만으로 결정하지 않습니다.
- 번호와 문구 앞뒤의 일부 표현을 인식합니다. 예를 들어 `저는 책 읽기를 선택할게요`가 가능합니다. 부정이나 여러 후보가 섞인 문장은 다시 확인합니다.
- 여러 감정 카드는 `1, 3`, `1번과 3번`, `기쁨, 설렘`처럼 적을 수 있습니다. 문구와 번호는 서버가 검증합니다.
- 화면에는 일반 텍스트만 표시합니다. HTML 태그나 스크립트를 넣지 마세요. 실제 사용자 발화, 개인정보, API 키를 콘텐츠에 넣지 마세요.
