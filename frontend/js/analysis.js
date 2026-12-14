import { button, element } from "./cards.js";

const $ = selector => document.querySelector(selector);
const panel = $("#analysis-panel");
const emptyHeading = $("#analysis-empty h3");
const initialHeading = emptyHeading.textContent;
const toggle = $("#toggle-analysis");
const history = $("#analysis-history");
const narrow = matchMedia("(max-width: 1023px)");
const entries = new Map(); // 현재 화면에 남은 사용자 말풍선과 분석 결과만 연결한다.
let selected = null;

const groups = [
  ["부정", { negation: "부정" }],
  ["강조·완화", { intensifier: "강조", mitigator: "완화" }],
  ["대조·전환", { contrast: "대조" }],
  ["시간·반복", { time: "시간", frequency: "반복" }],
];

function showSource(data) {
  // Kiwi 위치는 유니코드 코드 포인트 기준이다. 자바스크립트의 UTF-16 인덱스와 구분한다.
  const chars = Array.from(data.text);
  const source = $("#analysis-source");
  source.replaceChildren();
  let cursor = 0;
  const marks = [...data.linguistic_expressions];
  for (const [i, hit] of (data.emotion_lexicon ?? []).entries()) {
    const flags = data.emotion_context?.[i]?.flags ?? [];
    const negative = flags.includes("negated") || flags.includes("review_negation");
    // 겹치는 부분은 기존 언어 표현 색상을 우선한다.
    if (!data.linguistic_expressions.some(e =>
      e.start < hit.start + hit.length && hit.start < e.start + e.length)) {
      marks.push({ ...hit, type: negative ? "lexeme denied" : "lexeme" });
    }
  }
  for (const item of marks.sort((a, b) => a.start - b.start)) {
    if (item.start < cursor) continue;
    source.append(chars.slice(cursor, item.start).join(""), element("mark", item.type, item.text));
    cursor = item.start + item.length;
  }
  source.append(chars.slice(cursor).join(""));
}

function showExpressions(data) {
  const block = $("#analysis-expressions");
  block.replaceChildren();
  for (const [name, types] of groups) {
    const row = element("div", "expression-group");
    row.append(element("span", "group-name", name));
    const items = element("div", "expression-items");
    const grouped = new Map();
    for (const item of data.linguistic_expressions) {
      if (!types[item.type]) continue;
      const key = JSON.stringify([item.type, item.normalized, item.target]);
      if (!grouped.has(key)) grouped.set(key, []);
      grouped.get(key).push(item);
    }
    for (const hits of grouped.values()) {
      const item = hits[0];
      const line = element("details", "expression");
      const title = element("summary");
      title.append(element("mark", item.type, item.normalized));
      if (item.target) title.append(" → " + item.target);
      if (hits.length > 1) title.append(element("small", "repeat", hits.length + "회"));
      const positions = element("div", "positions");
      for (const hit of hits) {
        const parts = hit.token_indices.map(i => {
          const token = data.morphology[i];
          return token.form + "/" + token.pos;
        });
        positions.append(element("p", "analysis-note",
          types[hit.type] + " · " + hit.text + " · 시작 " + hit.start + " · " + parts.join(" + ")));
      }
      line.append(title, positions);
      items.append(line);
    }
    if (!items.childElementCount) items.append(element("span", "none", "없음"));
    row.append(items);
    block.append(row);
  }
}

const comparisonNames = {
  overlap: "공통 후보 있음", different: "후보가 다름", unmapped: "대응 항목 없음",
  model_only: "모델만 탐지", lexicon_only: "사전만 탐지", insufficient: "근거 부족",
  withheld: "문맥상 보류", model_unavailable: "모델 미연결", lexicon_unavailable: "사전 미연결",
  context_unavailable: "규칙 미연결",
};
const cueNames = {
  context: "문맥 확인", negated: "부정", neg_hint: "부정 단서", review_negation: "부정 범위 확인",
  internal_operator: "표현 내부 부정", boost: "강조", soft: "완화", contrast: "대조",
  coexist: "병렬", past: "과거", current: "현재", third_party: "제3자 가능성",
  self: "1인칭 단서", reported: "전언", uncertain: "불확실",
};

function showEvidence(data) {
  const fusion = $("#analysis-fusion");
  const words = $("#analysis-lexicon");
  const context = $("#analysis-context");
  for (const node of [fusion, words, context]) {
    node.replaceChildren();
    node.scrollTop = 0;
  }
  const { emotion_fusion: result, emotion_lexicon: hits, emotion_context: contexts } = data;
  $("#fusion-status").textContent = comparisonNames[result?.comparison] ?? "미연결";
  if (result) {
    const tags = element("div", "tags");
    for (const name of result.candidates) tags.append(element("span", "", name));
    if (result.candidates.length) fusion.append(tags);
    if (result.mixed) fusion.append(element("p", "analysis-note", "서로 다른 감정 표현이 함께 나타났어요."));
    fusion.append(element("p", "fusion-text", result.summary));
    if (result.reasons.length) {
      const evidence = element("details", "emotion-details");
      evidence.append(element("summary", "", "판단 근거 보기"));
      for (const reason of result.reasons) evidence.append(element("p", "analysis-note", reason));
      fusion.append(evidence);
    }
  }
  if (!hits?.length) words.append(element("p", "none", hits ? "탐지된 표현 없음" : "사전 미연결"));
  if (!contexts?.length) context.append(element("p", "none", contexts ? "분석할 표현 없음" : "문맥 분석 미연결"));
  const kinds = { noun: "명사", predicate: "용언", phrase: "관용·간접 표현" };
  for (const [i, hit] of (hits ?? []).entries()) {
    const ctx = contexts?.[i];
    const item = element("details", "emotion-details");
    const label = element("summary", "", hit.text + " → " + hit.term);
    if (ctx?.flags.some(f => f === "negated" || f === "review_negation")) label.classList.add("denied");
    item.append(label, element("p", "analysis-note", hit.id + " · " + hit.evidence +
      " · 시작 " + hit.start + " · 길이 " + hit.length));
    words.append(item, element("p", "analysis-note", kinds[hit.kind] + " · " + hit.emotions.join(", ")));
    if (!ctx) continue;
    const cues = ctx.flags.map(flag => (cueNames[flag] ?? flag) + " (" + (ctx.cues[flag] ?? []).join(", ") + ")");
    context.append(element("p", "cue-row", hit.term + " · " + (cues.join(" / ") || "별도 단서 없음")));
  }
}

function showEmotion(result) {
  const block = $("#analysis-emotion");
  block.replaceChildren();
  $("#emotion-method").textContent = result ? "TF-IDF + SVM" : "모델 미연결";
  if (!result) {
    block.append(element("p", "analysis-note", "로컬 감정 분류 모델을 사용할 수 없어요."));
    return;
  }

  const noFeatures = result.abstention_reason === "no_features";
  if (result.abstained) {
    block.append(element("p", "emotion-status", noFeatures
      ? "판단 보류 · 학습한 표현을 찾지 못했어요."
      : "판단 보류 · 기준을 넘은 감정이 없어요."));
  } else {
    for (const [title, key] of [["상위 감정", "groups"], ["세부 감정", "labels"]]) {
      const tags = element("div", "tags emotion-" + key);
      tags.append(...result[key].map(name => element("span", "", name)));
      block.append(element("h4", "", title), tags);
    }
    if (result.no_emotion) {
      block.append(element("p", "analysis-note",
        "‘없음’도 학습 자료에 있는 레이블이에요. 다른 감정과 함께 나올 수 있으며 중립을 뜻하지는 않아요."));
    }
  }
  block.append(element("p", "analysis-note", "이 문장에서 추정한 감정이에요. 심리 진단에 사용할 수 없어요."));
  const details = element("details", "emotion-details");
  const list = element("dl", "emotion-scores");
  for (const { label, score } of result.scores) {
    const value = Math.abs(score) < 0.0001 && score !== 0 ? score.toPrecision(3) : score.toFixed(4);
    list.append(element("dt", "", label), element("dd", !noFeatures && score > 0 ? "positive" : "", value));
  }
  details.append(element("summary", "", "모델 결정 점수 보기"),
    element("p", "analysis-note", noFeatures
      ? "문장에 대응하는 특성이 없어 모델의 기본값만 남았어요. 이 값은 확률이 아니에요."
      : "0보다 큰 점수의 감정을 표시해요. 점수는 확률이나 감정의 강도를 뜻하지 않아요."),
    list);
  block.append(details);
}

function showTokens(tokens) {
  const rows = document.createDocumentFragment();
  for (const token of tokens) {
    const row = element("tr");
    const pos = element("td");
    pos.append(element("code", "", token.pos), element("small", "", token.pos_name ?? "설명 미등록"));
    row.append(element("td", "", token.form), pos, element("td", "", token.lemma),
      element("td", "", token.start + " + " + token.length));
    rows.append(row);
  }
  $("#analysis-tokens").replaceChildren(rows);
  $(".token-table").scrollTop = 0;
}

function showSemantics(data) {
  const node = $("#analysis-semantic");
  const topic = data.topic_classification;
  const choice = data.test_recommendation;
  const model = data.modules.embeddings;
  const hold = data.sessionHold || choice?.hold_reason;
  node.replaceChildren(element("strong", "", topic?.primary ?? "주제 판단 보류"));
  if (topic?.hold_reason) node.append(element("p", "analysis-note", topic.hold_reason));
  const skipped = !model && data.rag_retrieval?.status === "skipped";
  node.append(element("p", "analysis-note",
    model ? "임베딩 연결 · " + model : skipped ? "임베딩 생략" : "임베딩 미연결"));
  if (hold) node.append(element("p", "recommendation-status", "추천 보류 · " + hold));
  else if (choice?.test_id) {
    node.append(element("p", "recommendation-status", "추천 · " + choice.title),
      element("p", "analysis-note", choice.reason));
  }
  if (!topic) return;
  const details = element("details", "emotion-details");
  details.append(element("summary", "", "상위 주제와 점수 보기"),
    element("h4", "", "주제별 코사인 유사도 평균"));
  for (const t of topic.top3) {
    details.append(element("p", "topic-score", t.name + " · " + t.cosine.toFixed(4)));
  }
  if (!data.sessionHold && choice?.score != null) {
    details.append(element("h4", "", "추천 점수 " + choice.score.toFixed(3)),
      element("p", "analysis-note", "테스트 코사인 유사도 " + choice.cosine.toFixed(4)));
    for (const [key, label] of Object.entries({semantic: "의미", topic: "주제", emotion: "감정"})) {
      const value = choice.components[key];
      details.append(element("p", "", label + " · " + (value == null ? "제외" :
        value.toFixed(3) + " × 가중치 " + choice.weights[key].toFixed(3))));
    }
  }
  details.append(element("p", "analysis-note", "유사도와 추천 점수는 확률이나 정확도를 뜻하지 않아요."));
  node.append(details);
}

function showReferences(result) {
  const labels = { matched: "검색 완료", skipped: "검색 생략", no_match: "일치 없음", unavailable: "미연결" };
  const status = $("#rag-status");
  const block = $("#analysis-rag");
  if (!status || !block) return;
  status.textContent = labels[result?.status] ?? "미연결";
  block.replaceChildren();
  if (!result) return;
  if (result.reason) block.append(element("p", "analysis-note", result.reason));
  if (result.status !== "matched") return;
  if (!Array.isArray(result.matches) || !result.matches.length ||
      !result.matches.every(hit => hit?.id && hit.title && hit.source_title && hit.approach &&
        hit.author && /^https:\/\//i.test(hit.url) && Number.isFinite(hit.cosine))) {
    status.textContent = "자료 표시 불가";
    return;
  }
  for (const hit of result.matches) {
    const details = element("details", "emotion-details");
    const link = element("a", "", hit.source_title);
    link.href = hit.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    details.append(element("summary", "", hit.title),
      element("p", "", hit.approach + " · 코사인 유사도 " + hit.cosine.toFixed(4)),
      element("small", "", hit.id + " · " + hit.author), link, element("small", "", hit.url));
    block.append(details);
  }
  if (result.matches.length) block.append(element("p", "analysis-note",
    "로컬 검색 결과예요. 유사도는 심리 상태의 확률이 아니며 대화 예시는 창작 자료예요."));
}

function render() {
  const data = entries.get(selected);
  $("#analysis-empty").hidden = Boolean(data);
  $("#analysis-content").hidden = !data;
  if (!data) {
    for (const id of ["source", "semantic", "rag", "fusion", "lexicon", "context", "emotion", "tokens", "keywords", "expressions"]) {
      $("#analysis-" + id)?.replaceChildren();
    }
    $("#emotion-method").textContent = "";
    $("#fusion-status").textContent = "";
    if ($("#rag-status")) $("#rag-status").textContent = "";
    for (const id of ["sentence", "keyword", "token"]) $("#" + id + "-count").textContent = "";
    return;
  }
  try {
    renderDetails(data);
  } catch {
    // 이전 메시지의 일부 결과와 섞어 보여 주지 않는다.
    $("#analysis-content").hidden = true;
    $("#analysis-empty").hidden = false;
    emptyHeading.textContent = "이 문장의 분석을 표시하지 못했어요";
  }
}

function renderDetails(data) {
  $("#sentence-count").textContent = data.sentences.length + "문장";
  $("#keyword-count").textContent = data.keywords.length + "개";
  $("#token-count").textContent = data.morphology.length + "개";
  showSource(data);
  showSemantics(data);
  showReferences(data.rag_retrieval);
  showEvidence(data);
  showEmotion(data.emotion_classification);
  if (data.emotion_fusion && data.emotion_classification) {
    $("#analysis-emotion").prepend(element("p", "analysis-note",
      "사전과 비교 · " + comparisonNames[data.emotion_fusion.comparison]));
  }
  const tags = $("#analysis-keywords");
  tags.replaceChildren(...data.keywords.map(word => element("span", "", word)));
  if (!data.keywords.length) tags.append(element("small", "none", "추출된 단어가 없어요."));
  showExpressions(data);
  showTokens(data.morphology);
  $("#analysis-details").scrollTop = 0;
}

function select(row) {
  selected = row;
  history.replaceChildren();
  let index = entries.size;
  for (const [node, data] of Array.from(entries).reverse()) {
    const chars = Array.from(data.text);
    const preview = chars.slice(0, 36).join("") + (chars.length > 36 ? "…" : "");
    const option = new Option(index + ". " + preview, String(index - 1));
    option.selected = node === selected;
    history.add(option);
    node.classList.toggle("inspecting", node === selected);
    index--;
  }
  if (!panel.hidden || !selected) render();
}

function setOpen(open) {
  panel.hidden = !open;
  document.body.classList.toggle("analysis-open", open);
  toggle.setAttribute("aria-expanded", String(open));
  const overlay = open && narrow.matches;
  $("#analysis-shade").hidden = !overlay;
  if ($("#shade").hidden) {
    $("main").inert = overlay;
    $("#sidebar").inert = overlay || matchMedia("(max-width: 850px)").matches;
  }
  if (open) render();
  if (overlay) $("#close-analysis").focus();
}

function dismiss() {
  setOpen(false);
  toggle.focus();
}

toggle.addEventListener("click", () => setOpen(panel.hidden));
$("#close-analysis").addEventListener("click", dismiss);
$("#analysis-shade").addEventListener("click", dismiss);
history.addEventListener("change", () => select(Array.from(entries.keys())[Number(history.value)]));
document.addEventListener("keydown", event => {
  if (!panel.hidden && event.key === "Escape") dismiss();
});
narrow.addEventListener("change", () => setOpen(!panel.hidden));

export function existingAnalysis(text, forTest = false) {
  for (const data of entries.values()) {
    if (data.text === text && forTest === data.testOnly) return data;
  }
  return null;
}

export function attachAnalysis(row, data, sessionHold = null, testOnly = false) {
  if (typeof data?.text !== "string") return;
  entries.set(row, { ...data, sessionHold, testOnly });
  const inspect = button("", "inspect", () => {
    select(row);
    if (panel.hidden) setOpen(true);
  });
  inspect.setAttribute("aria-label", "이 메시지 언어 분석 보기");
  inspect.title = "이 메시지 언어 분석 보기";
  inspect.append(toggle.querySelector("svg").cloneNode(true));
  row.insertBefore(inspect, row.querySelector("p"));
  select(row);
}

export function forgetAnalysis(row) {
  if (!entries.delete(row)) return;
  select(selected === row ? Array.from(entries.keys()).at(-1) ?? null : selected);
}

export function resetAnalysis() {
  entries.clear();
  setOpen(false);
  emptyHeading.textContent = initialHeading;
  select(null);
}
