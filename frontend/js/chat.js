import { button, catalogItem, element, introCard, questionCard, resultCard } from "./cards.js";
import { attachAnalysis, existingAnalysis, forgetAnalysis, resetAnalysis } from "./analysis.js?v=7";
import { RecommendationSession } from "./recommendations.js";
import { TestSession } from "./test-session.js";

const $ = selector => document.querySelector(selector);
const form = $("#chat-form");
const input = $("#message");
const welcome = $("#welcome");
const messages = $("#messages");
const scrollArea = $("#scroll-area");
const category = $("#category");
const sidebar = $("#sidebar");
const mobile = matchMedia("(max-width: 850px)");
const completed = new Set();
const recommendations = new RecommendationSession();

function dismissSuggestion() {
  messages.querySelector(".suggestion")?.remove();
}

function suggest(test, reason) {
  const card = introCard(test, {
    start: () => {
      if (pending || session) return;
      openTest(test);
      startQuestion();
    },
    cancel: () => {
      recommendations.decline();
      dismissSuggestion();
      addMessage("assistant", "네, 이 주제에서는 추천을 쉬어 갈게요.");
    },
  });
  card.classList.replace("intro", "suggestion");
  card.querySelector(".actions button").textContent = "나중에 할게요";
  card.querySelector(".description").after(element("p", "suggestion-reason", reason));
  card.querySelector(".eyebrow").prepend("추천 테스트 · ");
  messages.append(card);
  reveal(card);
}

let config;
let catalog = [];
let session = null;
let currentCard = null;
let answerRows = [];
let chatDraft = "";
let pending = null;
const consent = $("#ai-consent");
const aiChoice = $("#ai-choice");
const usage = $("#ai-usage");
let aiSession = null;
let sessionVersion = 0;
const context = [];

function clearContext() {
  context.length = 0;
  $(".mode").textContent = consent?.checked ? "OpenAI 대화" : "개발 모드";
}

async function resetAI() {
  const version = ++sessionVersion;
  if (!consent || !aiChoice) return;
  consent.checked = false;
  aiSession = null;
  aiChoice.hidden = true;
  if (usage) usage.textContent = "";
  clearContext();
  try {
    const data = await requestJSON("/api/chat/session", { method: "POST" });
    if (version !== sessionVersion) return;
    aiSession = data.session;
    aiChoice.hidden = !aiSession;
  } catch {
    // The optional AI endpoint must never disable local chat.
  }
}

consent?.addEventListener("change", clearContext);

function stopAI() {
  if (consent) consent.checked = false;
  clearContext();
}

async function requestJSON(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const error = new Error();
    if (typeof data.detail === "string") error.hint = data.detail;
    throw error;
  }
  return response.json();
}

function updateComposer(status = "") {
  const active = session?.phase === "active";
  if (consent) consent.disabled = Boolean(pending) || active;
  input.disabled = !config || session?.phase === "intro";
  input.readOnly = Boolean(pending);
  if (currentCard) {
    for (const node of currentCard.querySelectorAll(".choices, .confirm, .pause, .back")) {
      node.inert = Boolean(pending);
    }
  }
  input.placeholder = active
    ? (session.question.choices.length ? "번호나 선택지를 입력하세요" : "답변을 자유롭게 적어 주세요")
    : "메시지를 입력하세요";
  if (session?.phase === "intro") input.placeholder = "테스트를 시작하거나 취소해 주세요";
  input.style.height = "auto";
  input.style.height = input.scrollHeight + "px";
  const text = input.value.trim();
  const tooLong = Array.from(text).length > config?.message_limit;
  $("#send").disabled = input.disabled || !text || tooLong || Boolean(pending);
  $("#status").textContent = tooLong ? config.message_limit + "자 이내로 입력해 주세요." : status;
  $("#continuation").hidden = session?.phase !== "paused";
  $("#resume").disabled = Boolean(pending);
}

function showMenu(open) {
  const drawer = open && mobile.matches;
  const analysisOverlay = !$("#analysis-shade").hidden;
  sidebar.inert = analysisOverlay || (mobile.matches && !drawer);
  sidebar.classList.toggle("open", drawer);
  $("#shade").hidden = !drawer;
  $("main").inert = drawer || analysisOverlay;
  $("#open-menu").setAttribute("aria-expanded", String(drawer));
  if (drawer) $("#close-menu").focus();
}

function renderCatalog() {
  const filtered = catalog.filter(t => !category.value || t.category === category.value);
  $("#test-list").replaceChildren(...filtered.map(t => catalogItem(t, openTest, completed.has(t.id))));
  if (!filtered.length) {
    $("#test-list").append(element("p", "hint", "이 카테고리에는 아직 테스트가 없어요."));
  }
  $("#count").textContent = filtered.length;
  $("#completed-count").textContent = completed.size + "개";
  $("#quick").hidden = !catalog.length;
  $("#quick-list").replaceChildren(...catalog.slice(0, 3).map(t => catalogItem(t, openTest, false, true)));
}

function addMessage(speaker, text) {
  const row = element("div", "message " + speaker);
  const label = element("span", "sr-only", speaker === "assistant" ? "챗봇" : "나");
  row.append(label, element("p", "", text));
  messages.append(row);
  scrollArea.scrollTop = scrollArea.scrollHeight;
  return row;
}

function beginConversation() {
  if (welcome.hidden) return;
  welcome.hidden = true;
  messages.hidden = false;
  addMessage("assistant", config.greeting);
}

function reveal(node) {
  // 긴 카드도 첫 줄부터 읽을 수 있게 한다.
  scrollArea.scrollTop = scrollArea.scrollHeight;
  const offset = node.getBoundingClientRect().top - scrollArea.getBoundingClientRect().top;
  if (offset < 12) scrollArea.scrollTop += offset - 12;
}

function setCard(card) {
  currentCard?.remove();
  currentCard = card;
  messages.append(card);
  updateComposer();
  reveal(card);
}

function openTest(test) {
  showMenu(false);
  if (pending || !config) {
    updateComposer("답변을 받은 뒤 테스트를 선택해 주세요.");
    return;
  }
  if (session) {
    if (currentCard) reveal(currentCard);
    else scrollArea.scrollTop = scrollArea.scrollHeight;
    updateComposer("먼저 열어 둔 테스트를 마치거나 중단해 주세요.");
    return;
  }
  beginConversation();
  dismissSuggestion();
  session = new TestSession(test);
  chatDraft = input.value;
  input.value = "";
  setCard(introCard(test, { start: startQuestion, cancel: () => endTest(false) }));
}

function startQuestion() {
  if (pending) return;
  if (session.phase === "paused") chatDraft = input.value;
  input.value = session.start();
  setCard(questionCard(session, {
    submit: value => sendAnswer(value, false),
    back: previousQuestion,
    pause: pauseTest,
    stop: () => endTest(true),
  }));
  if (session.test.type === "free_text" && !mobile.matches) input.focus();
}

function previousQuestion() {
  if (pending || !session.index) return;
  session.previous(input.value);
  for (const row of answerRows.pop()) {
    forgetAnalysis(row);
    row.remove();
  }
  startQuestion();
}

function pauseTest() {
  if (pending) return;
  session.pause(input.value);
  currentCard.remove();
  currentCard = null;
  input.value = chatDraft;
  $("#paused-title").textContent = "일시 정지 · " + session.test.title;
  updateComposer();
  addMessage("assistant", "테스트를 잠시 멈췄어요. 편하게 이야기하다가 이어 하셔도 돼요.");
  input.focus();
}

function clearTest() {
  if (session?.phase !== "paused") input.value = chatDraft;
  session = null;
  answerRows = [];
  currentCard?.remove();
  currentCard = null;
  chatDraft = "";
  $("#paused-title").textContent = "";
  updateComposer();
}

function endTest(restart) {
  const test = session.test;
  if (session.phase === "active") {
    pending?.abort();
    pending = null;
  }
  clearTest();
  const row = addMessage("assistant", restart ? "테스트를 중단했어요." : "테스트를 취소했어요.");
  if (restart) {
    row.append(button("처음부터 다시 시작", "restart", () => openTest(test)));
    reveal(row);
  }
}

function resetChat() {
  resetAnalysis();
  resetAI();
  showMenu(false);
  pending?.abort();
  pending = null;
  clearTest();
  completed.clear();
  recommendations.reset();
  category.value = "";
  if (catalog.length) renderCatalog();
  messages.replaceChildren();
  messages.hidden = true;
  welcome.hidden = false;
  input.value = "";
  updateComposer();
  scrollArea.scrollTop = 0;
  if (!mobile.matches) input.focus();
}

// 일반 대화와 문항 답변은 동일한 전송 잠금과 초기화 경계를 사용한다.
async function post(path, body, success, failure) {
  const controller = new AbortController();
  pending = controller;
  updateComposer("답변을 기다리고 있어요…");
  const hint = setTimeout(() => {
    if (pending === controller) updateComposer("처음에는 모델과 자료를 준비하느라 시간이 걸려요. 잠시만 기다려 주세요.");
  }, 4000);
  const deadline = setTimeout(() => controller.abort(), 90000);
  let data;
  try {
    data = await requestJSON(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: controller.signal,
    });
    if (path.startsWith("/api/chat") && (typeof data?.reply !== "string" || !data.reply.trim())) {
      throw new Error("Invalid chat response");
    }
  } catch (reason) {
    if (pending !== controller) return;
    pending = null;
    failure?.();
    const notice = controller.signal.aborted ? "응답 대기 시간이 지났어요." : "전송하지 못했어요.";
    updateComposer(body.session ? "AI 응답을 확인하지 못해 유료 대화를 껐어요. 요청이 처리됐을 수 있어요."
      : reason.hint || notice + " 입력을 확인한 뒤 다시 보내 주세요.");
    return;
  } finally {
    clearTimeout(hint);
    clearTimeout(deadline);
  }
  if (pending !== controller) return;
  pending = null;
  let status = "";
  try {
    status = success(data) || "";
  } catch {
    status = "응답의 일부를 표시하지 못했어요. 새로고침하면 현재 대화가 지워져요.";
  } finally {
    updateComposer(status);
  }
}

function sendAnswer(value, typed) {
  if (pending || session?.phase !== "active") return;
  const test = session.test;
  const body = session.submission(value);
  const freeText = test.type === "free_text";
  const saved = freeText ? existingAnalysis(value.text, true) : null;
  const query = freeText && !saved ? "?analyze=true" : "";
  post("/api/tests/" + test.id + "/answer" + query, body, step => {
    currentCard.remove();
    currentCard = null;
    const prompt = addMessage("assistant", session.question.text);
    const row = addMessage("user", step.display);
    answerRows.push([prompt, row]);
    attachAnalysis(row, saved ?? step.analysis, "테스트 진행 중이에요.", true);
    session.accept(step);
    input.value = "";
    if (step.result) {
      completed.add(test.id);
      clearTest();
      renderCatalog();
      const card = resultCard(test, step.result, catalog, openTest);
      messages.append(card);
      if (step.result.follow_up) addMessage("assistant", step.result.follow_up);
      reveal(card);
    } else {
      startQuestion();
    }
    if (typed && !mobile.matches) input.focus();
  });
}

function sendMessage(text) {
  if (!text || pending || input.disabled || Array.from(text).length > config.message_limit) return;
  if (session?.phase === "active") {
    sendAnswer({ text }, true);
    return;
  }
  beginConversation();
  dismissSuggestion();
  const row = addMessage("user", text);
  input.value = "";
  const ai = consent?.checked && aiSession;
  const saved = ai ? null : existingAnalysis(text);
  const body = ai ? { message: text, session: aiSession, context } : { message: text };
  post(saved ? "/api/chat" : "/api/chat?analyze=true", body, data => {
    // 추천이나 패널의 표시 오류가 이미 받은 답변과 다음 전송을 막지 않게 한다.
    addMessage("assistant", data.reply);
    if (!mobile.matches) input.focus();
    if (ai && data.mode === "openai") {
      context.push({ user: Array.from(text).slice(0, 400).join(""),
        assistant: Array.from(data.reply).slice(0, 400).join("") });
      if (context.length > 3) context.shift();
    } else if (ai) {
      stopAI();
    }
    if (ai && usage && data.usage) {
      const {requests, tokens, estimated_usd} = data.usage;
      usage.textContent = `이번 세션 · ${requests}회 · ${tokens}토큰 · 예상 ${estimated_usd}달러 (예약분 포함)`;
    }
    const analysis = saved ?? data.analysis;
    const { test, hold } = data.mode === "fallback" ? { hold: "AI 응답 오류로 추천을 쉬어 갈게요." }
      : data.mode === "safety" ? { hold: "안전 안내를 우선해요." }
      : recommendations.decide(analysis, catalog, completed, Boolean(session));
    attachAnalysis(row, analysis, hold);
    if (test) suggest(test, analysis.test_recommendation.reason);
    if (data.analysis_unavailable || analysis === undefined || (analysis && typeof analysis.text !== "string")) {
      return "이 문장의 언어 분석을 완료하지 못했어요.";
    }
  }, () => {
    if (ai) stopAI();
    row.remove();
    input.value = text;
  });
}

input.addEventListener("input", () => updateComposer());
input.addEventListener("keydown", event => {
  if (event.key !== "Enter" || event.shiftKey || event.isComposing || event.keyCode === 229) return;
  event.preventDefault();
  if (!event.repeat) form.requestSubmit();
});
form.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(input.value.trim());
});
for (const button of document.querySelectorAll("#starters button")) {
  button.addEventListener("click", () => sendMessage(button.textContent.trim()));
}
category.addEventListener("change", renderCatalog);
$("#new-chat").addEventListener("click", resetChat);
$("#mobile-new").addEventListener("click", resetChat);
$("#open-menu").addEventListener("click", () => showMenu(true));
$("#all-tests").addEventListener("click", () => {
  category.value = "";
  renderCatalog();
  showMenu(true);
});
$("#close-menu").addEventListener("click", () => showMenu(false));
$("#shade").addEventListener("click", () => showMenu(false));
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && !$("#shade").hidden) {
    showMenu(false);
    $("#open-menu").focus();
  }
});
mobile.addEventListener("change", () => showMenu(false));
$("#resume").addEventListener("click", startQuestion);
$("#stop").addEventListener("click", () => endTest(true));
window.addEventListener("pageshow", event => {
  if (event.persisted) resetChat();
});

async function loadCatalog() {
  try {
    const data = await requestJSON("/api/tests");
    catalog = data.tests;
    for (const name of data.categories) category.add(new Option(name, name));
    renderCatalog();
  } catch {
    $("#test-list").replaceChildren(
      element("p", "hint", "테스트를 불러오지 못했어요."),
      button("다시 시도", "", loadCatalog)
    );
  }
}

async function init() {
  showMenu(false);
  input.value = "";
  try {
    config = await requestJSON("/api/config");
    document.title = config.name;
    for (const name of document.querySelectorAll(".app-name")) name.textContent = config.name;
    const [first, ...rest] = config.greeting.split("\n");
    $("#greeting").textContent = first;
    $("#invitation").textContent = rest.join("\n");
    for (const button of document.querySelectorAll("#starters button")) button.disabled = false;
    updateComposer();
    resetAI();
    await loadCatalog();
  } catch {
    $("#status").textContent = "설정을 불러오지 못했어요. 서버를 확인한 뒤 새로고침해 주세요.";
  }
}

init();
