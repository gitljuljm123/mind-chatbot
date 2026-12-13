// 한 번의 진행 기록만 보관한다. 점수와 결과는 서버만 결정한다.
export class TestSession {
  constructor(test) {
    this.test = test;
    this.phase = "intro";
    this.answers = [];
    this.drafts = new Map();
    this.selected = new Set();
  }

  get index() {
    return this.answers.length;
  }

  get question() {
    return this.test.questions[this.index];
  }

  start() {
    const draft = this.drafts.get(this.index);
    this.selected = new Set(draft?.numbers);
    this.phase = "active";
    return draft?.text ?? "";
  }

  saveDraft(text) {
    this.drafts.set(this.index, { text, numbers: [...this.selected] });
  }

  pause(text) {
    this.saveDraft(text);
    this.phase = "paused";
  }

  previous(text) {
    if (this.index === 0) return;
    this.saveDraft(text);
    const previous = this.answers.pop();
    this.drafts.set(this.index, previous);
  }

  submission(value) {
    // 수정 중인 문항 이후의 임시 답변은 제출 목록에 넣지 않는다.
    return {
      previous: this.answers,
      answer: { question_id: this.question.id, ...value },
    };
  }

  accept(step) {
    this.drafts.delete(this.index);
    this.answers.push(step.answer);
    this.phase = step.result ? "complete" : "active";
  }
}
