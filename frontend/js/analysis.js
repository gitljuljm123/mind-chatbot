import { button, element } from "./cards.js";

const $ = selector => document.querySelector(selector);
const panel = $("#analysis-panel");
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
  for (const item of data.linguistic_expressions) {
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

function render() {
  const data = entries.get(selected);
  $("#analysis-empty").hidden = Boolean(data);
  $("#analysis-content").hidden = !data;
  if (!data) {
    for (const id of ["source", "emotion", "tokens", "keywords", "expressions"]) {
      $("#analysis-" + id).replaceChildren();
    }
    $("#emotion-method").textContent = "";
    for (const id of ["sentence", "keyword", "token"]) $("#" + id + "-count").textContent = "";
    return;
  }
  $("#sentence-count").textContent = data.sentences.length + "문장";
  $("#keyword-count").textContent = data.keywords.length + "개";
  $("#token-count").textContent = data.morphology.length + "개";
  showSource(data);
  showEmotion(data.emotion_classification);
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

export function existingAnalysis(text) {
  for (const data of entries.values()) {
    if (data.text === text) return data;
  }
  return null;
}

export function attachAnalysis(row, data) {
  if (!data) return;
  entries.set(row, data);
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
  select(null);
}
