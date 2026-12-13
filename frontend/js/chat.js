"use strict";

const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const send = document.querySelector("#send");
const statusLine = document.querySelector("#status");
const welcome = document.querySelector("#welcome");
const greeting = document.querySelector("#greeting");
const starters = document.querySelectorAll("#starters button");
const messages = document.querySelector("#messages");
const scrollArea = document.querySelector("#scroll-area");

let messageLimit = 0;
let pending = null;

async function requestJSON(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function updateComposer(status = "") {
  input.style.height = "auto";
  input.style.height = `${input.scrollHeight}px`;
  const text = input.value.trim();
  const tooLong = Array.from(text).length > messageLimit;
  send.disabled = !text || tooLong || Boolean(pending);
  statusLine.textContent = tooLong ? `${messageLimit}자 이내로 입력해 주세요.` : status;
}

function addMessage(speaker, text) {
  const row = document.createElement("div");
  row.className = `message ${speaker}`;
  const label = document.createElement("span");
  label.className = "sr-only";
  label.textContent = speaker === "assistant" ? "챗봇" : "나";
  const bubble = document.createElement("p");
  bubble.textContent = text;
  row.append(label, bubble);
  messages.append(row);
  scrollArea.scrollTop = scrollArea.scrollHeight;
  return row;
}

function resetChat() {
  pending?.abort();
  pending = null;
  if (!messageLimit) return;
  messages.replaceChildren();
  messages.hidden = true;
  welcome.hidden = false;
  input.value = "";
  input.readOnly = false;
  updateComposer();
  scrollArea.scrollTop = 0;
  input.focus();
}

async function sendMessage(text) {
  if (!text || pending || !messageLimit || Array.from(text).length > messageLimit) return;

  if (!welcome.hidden) {
    welcome.hidden = true;
    messages.hidden = false;
    addMessage("assistant", greeting.textContent);
  }
  const row = addMessage("user", text);
  const controller = new AbortController();
  pending = controller;
  input.value = "";
  input.readOnly = true;
  updateComposer("답변을 기다리고 있어요…");
  let error = "";

  try {
    const response = await requestJSON("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
      signal: controller.signal,
    });
    if (pending === controller) addMessage("assistant", response.reply);
  } catch {
    if (pending !== controller) return;
    row.remove();
    input.value = text;
    error = "전송하지 못했어요. 연결을 확인한 뒤 다시 보내 주세요.";
  } finally {
    // 초기화 이전의 응답이 새 대화에 섞이지 않도록 요청을 구별한다.
    if (pending === controller) {
      pending = null;
      input.readOnly = false;
      updateComposer(error);
      input.focus();
    }
  }
}

input.addEventListener("input", () => updateComposer());
input.addEventListener("keydown", (event) => {
  if (event.key !== "Enter" || event.shiftKey || event.isComposing || event.keyCode === 229) return;
  event.preventDefault();
  if (!event.repeat) form.requestSubmit();
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(input.value.trim());
});

for (const button of starters) {
  button.addEventListener("click", () => sendMessage(button.textContent.trim()));
}
document.querySelector("#new-chat").addEventListener("click", resetChat);

async function init() {
  try {
    const config = await requestJSON("/api/config");
    document.title = config.name;
    document.querySelector("#app-name").textContent = config.name;
    greeting.textContent = config.greeting;
    messageLimit = config.message_limit;
    input.disabled = false;
    for (const button of starters) button.disabled = false;
    updateComposer();
  } catch {
    statusLine.textContent = "설정을 불러오지 못했어요. 서버를 확인한 뒤 새로고침해 주세요.";
  }
}

init();
