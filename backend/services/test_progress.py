"""요청 한 건에서 순서와 답변을 검증한다. 사용자별 서버 저장소는 두지 않는다."""

from backend.nlp.choice_matching import recognize_choices
from backend.schemas.psychology_test import PsychologyTest, Question
from backend.schemas.test_answer import Answer, Step, Submission
from backend.services.test_results import calculate_result, display_answer


def validate_answer(question: Question, answer: Answer) -> Answer:
    if question.id != answer.question_id:
        raise ValueError("문항 순서가 맞지 않아요. 테스트를 다시 시작해 주세요.")
    if not question.choices:
        if answer.text is None:
            raise ValueError("답변을 글로 적어 주세요.")
        return answer

    numbers = answer.numbers
    if numbers is None:
        numbers = recognize_choices(answer.text, question)
    if len(numbers) != len(set(numbers)) or any(n < 1 or n > len(question.choices) for n in numbers):
        raise ValueError("목록에 있는 번호를 한 번씩만 골라 주세요.")
    if not question.min_select <= len(numbers) <= question.max_select:
        if question.min_select == question.max_select:
            raise ValueError(f"선택지를 {question.min_select}개 골라 주세요.")
        raise ValueError(f"선택지를 {question.min_select}~{question.max_select}개 골라 주세요.")
    return Answer(question_id=question.id, numbers=numbers)


def submit_answer(test: PsychologyTest, submission: Submission) -> Step:
    submitted = [*submission.previous, submission.answer]
    if len(submitted) > len(test.questions):
        raise ValueError("이미 마지막 문항에 답하셨어요.")
    answers = [validate_answer(test.questions[i], a) for i, a in enumerate(submitted)]
    current = answers[-1]
    complete = len(answers) == len(test.questions)
    return Step(
        answer=current,
        display=display_answer(test.questions[len(answers) - 1], current),
        result=calculate_result(test, answers) if complete else None,
    )
