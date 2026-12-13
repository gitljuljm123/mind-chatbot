"""검증을 마친 현재 답변들로만 결과를 만든다. 이전 총점은 사용하지 않는다."""

from backend.schemas.psychology_test import PsychologyTest, Question
from backend.schemas.test_answer import Answer, Outcome


def display_answer(question: Question, answer: Answer) -> str:
    if answer.text is not None:
        return answer.text
    return ", ".join(question.choices[n - 1].text for n in answer.numbers)


def calculate_result(test: PsychologyTest, answers: list[Answer]) -> Outcome:
    pairs = list(zip(test.questions, answers, strict=True))
    summary = [display_answer(q, answer) for q, answer in pairs]
    choices = [q.choices[n - 1] for q, a in pairs for n in a.numbers or []]
    score = None
    if test.type == "score":
        score = sum(c.score for c in choices)
        ids = [next(r.result_id for r in test.ranges if r.min <= score <= r.max)]
    elif test.type == "free_text":
        # 마무리 문구는 모든 응답에 공통이다. 입력 문장은 요약란에 원문 그대로 표시한다.
        ids = list(test.results)
    else:
        ids = list(dict.fromkeys(c.result_id for c in choices))

    sections = [test.results[key] for key in ids]
    follow_up = next((s.follow_up for s in sections if s.follow_up), test.follow_up)
    related = [target for s in sections for target in s.related_ids] + test.related_ids
    return Outcome(
        sections=sections, score=score, summary=summary, follow_up=follow_up,
        related_ids=list(dict.fromkeys(related)),
    )
