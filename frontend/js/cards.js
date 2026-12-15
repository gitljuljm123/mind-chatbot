// 모든 가변 문구는 텍스트로만 렌더링한다.
export function element(tag, className = "", text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

export function button(label, style, handler) {
  const node = element("button", style, label);
  node.type = "button";
  node.addEventListener("click", event => {
    if (node.isConnected && !node.disabled && event.detail < 2) handler();
  });
  return node;
}

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS(svg.namespaceURI, "use");
  use.setAttribute("href", "#" + name);
  svg.setAttribute("aria-hidden", "true");
  svg.append(use);
  return svg;
}

function picture(path, fallback = "image_choice") {
  const frame = element("span", "picture");
  const placeholder = () => {
    frame.classList.add("fallback");
    frame.replaceChildren(icon(fallback), "이미지 준비 중");
  };
  if (!path) {
    frame.classList.add("fallback", "type-art", fallback);
    frame.append(icon(fallback));
  } else {
    const image = new Image();
    image.alt = "";
    image.addEventListener("error", placeholder, { once: true });
    image.src = "/static/assets/images/" + path;
    frame.append(image);
  }
  return frame;
}

function meta(test) {
  return test.category + " · " + test.minutes + "분";
}

export function catalogItem(test, open, done, quick = false) {
  const node = button("", quick ? "preview" : "catalog-item", () => open(test));
  node.dataset.testId = test.id;
  const tile = element("span", "tile " + test.type);
  tile.append(icon(test.type));
  const copy = element("span", "copy");
  copy.append(element("strong", "", test.title), element("small", "", meta(test)));
  node.append(quick ? picture(test.image, test.type) : tile, copy);
  if (done) {
    const mark = element("span", "done");
    mark.append(icon("check"), element("span", "sr-only", "완료"));
    node.append(mark);
  } else if (quick) {
    node.append(icon("arrow"));
  }
  return node;
}

function disclaimer(test) {
  return element("p", "disclaimer", test.notice || "자기 탐색을 위한 활동이며 의료 진단에 사용할 수 없어요.");
}

export function introCard(test, actions) {
  const card = element("article", "card intro");
  if (test.image) card.append(picture(test.image));
  card.append(
    element("small", "eyebrow", meta(test) + " · " + test.questions.length + "문항 · " + test.nature),
    element("h2", "", test.title),
    element("p", "description", test.intro),
    disclaimer(test)
  );
  if (test.sources.length || test.usage) {
    const details = element("details");
    details.append(element("summary", "", "출처 및 사용 조건"));
    for (const line of [...test.sources, test.usage]) {
      if (line) details.append(element("p", "", line));
    }
    card.append(details);
  }
  const controls = element("div", "actions");
  controls.append(button("취소", "", actions.cancel), button("시작하기", "primary", actions.start));
  card.append(controls);
  return card;
}

function choiceButtons(session, submit) {
  const { question, test, selected } = session;
  const multi = test.type === "emotion_card";
  const grid = element("div", "choices " + test.type);
  const confirm = button("선택 완료", "primary confirm", () => submit({ numbers: [...selected] }));
  const refresh = () => {
    confirm.disabled = selected.size < question.min_select;
    confirm.textContent = "선택 완료 (" + selected.size + "/" + question.max_select + ")";
    Array.from(grid.children).forEach((option, i) => {
      option.setAttribute("aria-pressed", String(selected.has(i + 1)));
      option.disabled = multi && question.max_select > 1 &&
        !selected.has(i + 1) && selected.size >= question.max_select;
    });
  };
  question.choices.forEach((choice, index) => {
    const number = index + 1;
    const option = button("", "option", () => {
      if (!multi) return submit({ numbers: [number] });
      if (selected.has(number)) selected.delete(number);
      else {
        if (question.max_select === 1) selected.clear();
        selected.add(number);
      }
      refresh();
    });
    if (test.type === "image_choice" || choice.image) option.append(picture(choice.image));
    const copy = element("span", "copy");
    copy.append(element("strong", "", choice.text));
    if (choice.description) copy.append(element("small", "", choice.description));
    option.append(element("span", "number", String(number)), copy);
    grid.append(option);
  });
  refresh();
  return multi ? [grid, confirm] : [grid];
}

export function questionCard(session, actions) {
  const { test, question, index } = session;
  const card = element("article", "card question");
  const header = element("div", "question-heading");
  const count = test.questions.length;
  header.append(element("small", "eyebrow", test.title), element("span", "", (index + 1) + " / " + count));
  const progress = element("progress");
  progress.max = count;
  progress.value = index + 1;
  progress.setAttribute("aria-label", "현재 문항");
  card.append(header, progress, element("h2", "", question.text));
  if (test.type === "free_text") {
    card.append(element("p", "hint", "아래 입력창에 자유롭게 적어 주세요."));
  } else {
    if (test.type === "emotion_card") {
      const { min_select: min, max_select: max } = question;
      const range = min === max ? min : min + "~" + max;
      card.append(element("p", "hint", range + "개를 골라 주세요. 번호는 쉼표로 구분해도 돼요."));
    }
    card.append(...choiceButtons(session, actions.submit));
  }
  const controls = element("div", "actions");
  if (index) controls.append(button("이전 문항", "back", actions.back));
  controls.append(button("일시 정지", "pause", actions.pause), button("중단", "stop", actions.stop));
  card.append(controls);
  return card;
}

export function resultCard(test, result, catalog, open) {
  const card = element("article", "card result");
  const image = result.sections.find(s => s.image)?.image ?? test.image;
  if (image) card.append(picture(image));
  let label = test.title + " · 결과";
  if (result.score !== null) label += " · 합계 " + result.score + "점";
  card.append(element("small", "eyebrow", label));
  for (const section of result.sections) {
    card.append(element("h2", "", section.title));
    if (section.keywords.length) {
      const tags = element("div", "tags");
      for (const keyword of section.keywords) tags.append(element("span", "", keyword));
      card.append(tags);
    }
    card.append(element("p", "description", section.description));
  }
  const summary = element("div", "summary");
  summary.append(element("strong", "", "나의 답변"));
  result.summary.forEach((value, i) => {
    if (result.summary.length > 1) summary.append(element("small", "", test.questions[i].text));
    summary.append(element("p", "", value));
  });
  card.append(summary, disclaimer(test));
  const links = element("div", "links");
  for (const id of result.related_ids) {
    const related = catalog.find(item => item.id === id);
    if (related) links.append(button(related.title, "related", () => open(related)));
  }
  if (links.childElementCount) card.append(element("h3", "", "함께 해 볼 테스트"), links);
  card.append(button("다시 검사하기", "retry", () => open(test)));
  return card;
}
