// Only the current tab holds this history. Never mutate cached language analysis.
export class RecommendationSession {
  reset() {
    this.lastId = null;
    this.declined = null;
    this.topic = null;
    this.cooldown = false;
  }

  constructor() {
    this.reset();
  }

  decide(data, catalog, completed, busy) {
    const choice = data?.test_recommendation;
    if (!choice) return {};
    const topic = data.topic_classification?.primary;
    const hold = reason => ({ hold: reason });
    if (busy) return hold("테스트 진행 중이에요.");
    const recent = this.cooldown;
    this.cooldown = false;
    if (choice.declined) {
      this.declined = this.topic ?? topic ?? "unknown";
      this.topic = this.topic ?? topic;
      return {};
    }
    if (topic && topic !== this.topic) {
      this.topic = topic;
      this.declined = null;
      this.lastId = null;
    }
    if (!choice.test_id || choice.hold_reason) return {};
    if (this.declined) return hold("이 주제의 추천을 나중에 받기로 하셨어요.");
    if (completed.has(choice.test_id)) return hold("이미 완료한 테스트예요.");
    if (this.lastId === choice.test_id || recent) return hold("최근에 추천을 드려 잠시 쉬어 갈게요.");
    const test = catalog.find(t => t.id === choice.test_id);
    if (!test) return hold("목록에서 테스트를 찾지 못했어요.");
    this.lastId = test.id;
    this.cooldown = true;
    return { test };
  }

  decline() {
    this.declined = this.topic ?? "unknown";
  }
}
