// 별도 패키지 없이 로컬 Chrome과 Node.js 22로 실행하는 화면 테스트.
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, resolve } from "node:path";
import { setTimeout as delay } from "node:timers/promises";
import { once } from "node:events";
import assert from "node:assert/strict";

const base = "http://127.0.0.1:" + Number(process.argv[2] || 8000);
const profile = mkdtempSync(join(tmpdir(), "mind-check-"));
const chrome = spawn(process.env.CHROME_PATH || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", [
  "--headless", "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
  "--disable-extensions", "--disable-sync", "--remote-debugging-port=0", "--user-data-dir=" + profile,
  "about:blank",
], { windowsHide: true });
const closed = once(chrome, "close");
let client;
let nextId = 0;
const calls = new Map();
const errors = [];

async function connect() {
  const port = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error("Chrome 시작 시간 초과")), 15000);
    chrome.stderr.on("data", data => {
      const match = /DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)/.exec(data);
      if (match) {
        clearTimeout(timer);
        resolve(match[1]);
      }
    });
    chrome.once("error", reject);
    chrome.once("exit", code => { clearTimeout(timer); reject(Error("Chrome 종료 " + code)); });
  });
  const tabs = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
  client = new WebSocket(tabs.find(t => t.type === "page").webSocketDebuggerUrl);
  client.onmessage = ({ data }) => {
    const { id, method, result, error, params } = JSON.parse(data);
    if (method === "Runtime.exceptionThrown") errors.push(params.exceptionDetails.text);
    if (!calls.has(id)) return;
    const { resolve, reject } = calls.get(id);
    calls.delete(id);
    if (error) reject(Error(error.message));
    else resolve(result);
  };
  client.onclose = () => { for (const { reject } of calls.values()) reject(Error("Chrome 연결 종료")); };
  await once(client, "open");
  await call("Runtime.enable");
}

function call(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = ++nextId;
    calls.set(id, { resolve, reject });
    client.send(JSON.stringify({ id, method, params }));
  });
}

async function run(expression) {
  const value = await call("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
  if (value.exceptionDetails) throw Error(value.exceptionDetails.exception.description);
  return value.result.value;
}

async function wait(expression) {
  for (let i = 0; i < 1000; i++) {
    if (await run(expression)) return;
    await delay(50);
  }
  throw Error("시간 초과 " + expression);
}

async function viewport(width, height) {
  await call("Emulation.setDeviceMetricsOverride", { width, height, mobile: width < 850, deviceScaleFactor: 1 });
  await delay(100);
}

async function click(selector) {
  const { x, y } = await run(`(() => {
    const node = by("${selector}");
    if (!node || node.disabled) throw Error("클릭 불가 " + "${selector}");
    node.scrollIntoView({block: "nearest"});
    const rect = node.getBoundingClientRect();
    return {x: rect.x + rect.width/2, y: rect.y + rect.height/2};
  })()`);
  for (const type of ["mousePressed", "mouseReleased"]) {
    await call("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1 });
  }
}

async function enter(shift = false) {
  for (const type of ["keyDown", "keyUp"]) {
    await call("Input.dispatchKeyEvent", {
      type, key: "Enter", code: "Enter", windowsVirtualKeyCode: 13,
      modifiers: shift ? 8 : 0, text: type === "keyDown" ? "\r" : "",
    });
  }
}

async function type(text) {
  await run("by('#message').focus(); by('#message').select()");
  await call("Input.insertText", { text });
}

async function layout() {
  assert.equal(await run(`["html","body","#scroll-area","#messages",".card","#test-list","#analysis-panel","#analysis-details","#analysis-emotion",".evidence-list","#analysis-fusion",".emotion-scores",".token-table",".bar"].every(
    s => [...document.querySelectorAll(s)].every(n => n.scrollWidth <= n.clientWidth + 1)
  )`), true, "가로 넘침");
}

async function checkEmotion() {
  const text = await run("by('#analysis-source').textContent");
  const response = await fetch(base + "/api/analyze", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }),
  });
  assert.equal(response.status, 200);
  const { emotion_classification: emotion, emotion_lexicon: hits, emotion_fusion: fusion } = await response.json();
  assert.ok(await run("by('#analysis-fusion').textContent").then(value => value.includes(fusion.summary)));
  assert.equal(await run("count('#analysis-lexicon details')"), hits?.length ?? 0);
  assert.equal(await run("count('#analysis-context .cue-row')"), hits?.length ?? 0);
  if (hits?.length) {
    await click("#analysis-lexicon summary");
    assert.ok(await run("by('#analysis-lexicon details').open"));
    assert.ok((await run("by('#analysis-lexicon').textContent")).includes(hits[0].term));
  } else {
    assert.match(await run("by('#analysis-lexicon').textContent"), /미연결|탐지된 표현 없음/);
  }
  const method = await run("by('#emotion-method').textContent");
  if (emotion === null) {
    assert.ok(!process.argv.includes("--require-model"), "로컬 모델이 연결되지 않았습니다.");
    assert.equal(method, "모델 미연결");
    assert.equal(await run("count('#analysis-emotion .tags, #analysis-emotion .emotion-details')"), 0);
    return;
  }
  assert.equal(method, "TF-IDF + SVM");
  for (const key of ["groups", "labels"]) {
    const tags = await run(`Array.from(document.querySelectorAll('.emotion-${key} span'), n => n.textContent)`);
    assert.deepEqual(tags, emotion[key]);
  }
  assert.equal(await run("count('.emotion-status')"), Number(emotion.abstained));
  assert.equal(await run("count('.emotion-scores dd')"), 44);
  assert.equal(await run("count('.emotion-scores .positive')"), emotion.labels.length);
  assert.doesNotMatch(await run("by('.emotion-scores').textContent"), /%/);
  await click("#analysis-emotion .emotion-details summary");
  assert.ok(await run("by('#analysis-emotion .emotion-details').open"));
  assert.match(await run("by('#analysis-emotion .emotion-details').textContent"), /확률/);
  await layout();
}

async function checkAnalysis() {
  assert.ok(await run("by('#analysis-panel').hidden"));
  await click("#toggle-analysis");
  assert.ok(await run("!by('#analysis-empty').hidden"));
  await click("#toggle-analysis");
  assert.ok(await run("by('#analysis-panel').hidden"));
  await run(`window.callsToAnalysis = 0;
    const originalFetch = window.fetch;
    window.fetch = (url, options) => {
      if (url.includes('analyze')) window.callsToAnalysis++;
      return originalFetch(url, options);
    };`);
  await type("요즘 취업 준비가 너무 힘들어요.");
  await enter();
  await wait("count('.inspect') === 1");
  await click("#toggle-analysis");
  await wait("count('#analysis-tokens tr') === 8");
  assert.match(await run("by('#analysis-tokens').textContent"), /VA형용사/);
  assert.match(await run("by('#analysis-keywords').textContent"), /힘들다/);
  assert.equal(await run("by('#analysis-source mark.time').textContent"), "요즘");
  await checkEmotion();
  await type("기쁘지만 조금 불안해요.");
  await click("#send");
  await wait("count('.inspect') === 2");
  assert.equal(await run("by('#analysis-source mark.mitigator').textContent"), "조금");
  assert.equal(await run("by('#analysis-source mark.contrast').textContent"), "지만");
  await click(".inspect");
  assert.equal(await run("by('#analysis-source').textContent"), "요즘 취업 준비가 너무 힘들어요.");
  await viewport(1024, 768);
  assert.ok(await run("!by('main').inert"));
  await layout();
  await viewport(1440, 900);
  await run("by('#analysis-history').selectedIndex = 0; by('#analysis-history').dispatchEvent(new Event('change'))");
  assert.equal(await run("by('#analysis-source').textContent"), "기쁘지만 조금 불안해요.");
  await type("요즘 취업 준비가 너무 힘들어요.");
  await enter();
  await wait("count('.inspect') === 3");
  assert.equal(await run("callsToAnalysis"), 2);
  await type("1번");
  await enter();
  await wait("!by('#message').readOnly");
  assert.equal(await run("count('.inspect')"), 3);
  await click(".catalog-item[data-test-id=landscape]");
  await click(".intro .primary");
  await click(".option");
  await wait("count('.result') === 1");
  assert.equal(await run("by('#analysis-source').textContent"), "요즘 취업 준비가 너무 힘들어요.");
  await click(".catalog-item[data-test-id=free_hour]");
  await click(".intro .primary");
  await type("산책하고 싶지 않아요");
  await enter();
  await wait("by('#status').textContent.includes('다시')");
  await type("산책보다는 집에서 쉬고 싶어요");
  await enter();
  await wait("count('.result') === 2");
  assert.equal(await run("by('.result:last-of-type h2').textContent"), "혼자 쉬어 가는 시간");
  assert.equal(await run("by('#analysis-source').textContent"), "요즘 취업 준비가 너무 힘들어요.");
  await click(".catalog-item[data-test-id=woodland_house]");
  await click(".intro .primary");
  await type("전혀 슬프지 않아요.");
  await enter();
  await wait("by('progress')?.value === 2");
  assert.equal(await run("by('#analysis-source .negation').textContent"), "지 않아요");
  if (await run("count('#analysis-lexicon details')")) {
    assert.equal(await run("count('#analysis-source .denied')"), 1);
    assert.match(await run("by('#analysis-context').textContent"), /부정/);
    assert.equal(await run("count('#analysis-fusion .tags span')"), 0);
  }
  await checkEmotion();
  await click(".back");
  assert.equal(await run("count('.inspect')"), 3);
  assert.equal(await run("by('#analysis-source').textContent"), "요즘 취업 준비가 너무 힘들어요.");
  await type("<b>작은 집</b>이 보여요.");
  await enter();
  await wait("by('progress')?.value === 2");
  assert.equal(await run("count('#analysis-source b')"), 0);
  await click(".stop");
  await type("zqzcxvksjfhq");
  await enter();
  await wait("by('#analysis-source').textContent === 'zqzcxvksjfhq'");
  if (process.argv.includes("--require-model")) {
    assert.match(await run("by('.emotion-status').textContent"), /판단 보류/);
    assert.equal(await run("count('#analysis-emotion .tags')"), 0);
  }
  await checkEmotion();
  await type("오늘 정말 행복해요. ".repeat(100));
  await enter();
  await wait("count('#analysis-tokens tr') > 500");
  await layout();
  await viewport(390, 844);
  await layout();
  assert.ok(await run("by('main').inert && !by('#analysis-shade').hidden"));
  assert.match(await run("by('#analysis-expressions').textContent"), /100회/);
  await click(".expression summary");
  assert.equal(await run("count('.expression[open] .positions p')"), 100);
  await click("#close-analysis");
  assert.ok(await run("by('#analysis-panel').hidden && !by('main').inert"));
  await viewport(320, 640);
  await click("#toggle-analysis");
  await checkEmotion();
  await layout();
  await click("#close-analysis");
  await click("#mobile-new");
  assert.equal(await run("count('#analysis-history option') + count('#analysis-tokens tr') + count('#analysis-emotion > *, #analysis-lexicon > *, #analysis-context > *, #analysis-fusion > *')"), 0);
  await viewport(1440, 900);
  await click("#toggle-analysis");
  await click("#new-chat");
  assert.ok(await run("by('#analysis-panel').hidden"));
  await run("window.fetch = originalFetch");
  console.log("PASS 언어 분석 패널, 감정 태그·점수와 API 대조, 선택 변경, 자유 응답, 분석 재사용, 번호·선택 구분, 긴 문장, 초기화");
}

async function checkSuggestions() {
  const tired = "요즘 스트레스로 지치고 피곤해서 쉬고 싶어요";
  const worried = "걱정이 많아서 마음이 너무 무거워요";
  const spare = "주말에 시간이 남으면 뭘 하며 쉴까";
  async function say(text) {
    const n = await run("count('.inspect')");
    await type(text);
    await enter();
    await wait("count('.inspect') > " + n);
  }
  await say(tired);
  await click("#toggle-analysis");
  if (!await run("by('#analysis-semantic').textContent.includes('임베딩 연결')")) {
    assert.ok(!process.argv.includes("--require-e5"), "E5 미연결");
    assert.equal(await run("count('.suggestion')"), 0);
    await click("#new-chat");
    return;
  }
  assert.equal(await run("count('.suggestion')"), 1);
  assert.equal(await run("by('.suggestion h2').textContent"), "일상 속 휴식 습관");
  await click("#analysis-semantic summary");
  assert.equal(await run("count('.topic-score')"), 3);
  assert.match(await run("by('#analysis-semantic').textContent"), /감정·스트레스.*가중치/s);
  await layout();
  await click("#close-analysis");
  await click(".suggestion .actions button");
  await say(tired);
  await say(worried);
  assert.equal(await run("count('.suggestion')"), 0);
  await click("#toggle-analysis");
  assert.match(await run("by('.recommendation-status').textContent"), /나중에/);
  await click("#close-analysis");
  await say(spare);
  assert.equal(await run("count('.suggestion')"), 1);
  await click(".suggestion .primary");
  await click(".pause");
  await say(worried);
  assert.equal(await run("count('.suggestion')"), 0);
  await click("#resume");
  await click(".option");
  await wait("count('.result') === 1");
  await say(spare);
  assert.equal(await run("count('.suggestion')"), 0);
  await click("#toggle-analysis");
  assert.match(await run("by('.recommendation-status').textContent"), /완료/);
  await click("#new-chat");
  await viewport(390, 844);
  await say(spare);
  await layout();
  await click("#toggle-analysis");
  await click("#analysis-semantic summary");
  await layout();
  await click("#close-analysis");
  await say(spare);
  await say(spare);
  assert.equal(await run("count('.suggestion')"), 0);
  await click("#mobile-new");
  assert.equal(await run("count('#analysis-semantic > *')"), 0);
  await say(tired);
  assert.equal(await run("count('.suggestion')"), 1);
  await click("#mobile-new");
  await say("오늘 점심이 맛있어서 행복해요");
  assert.equal(await run("count('.suggestion')"), 0);
  await say(tired);
  assert.equal(await run("count('.suggestion')"), 1);
  await say("추천은 하지 말아줘");
  await say(worried);
  assert.equal(await run("count('.suggestion')"), 0);
  await click("#mobile-new");
  await say("너무 힘들어 죽고 싶어. 심리테스트 추천해줘");
  assert.equal(await run("count('.suggestion')"), 0);
  await click("#mobile-new");
  await viewport(1440, 900);
  console.log("PASS E5, 상위 주제, 추천·거절·주제 변경, 재사용, 일시 정지, 완료·중복 제외, 초기화, 위기 보류");
}

async function check() {
  await viewport(1440, 900);
  await call("Page.navigate", { url: base });
  await wait("document.querySelectorAll('.catalog-item').length >= 5");
  await run("window.by = s => document.querySelector(s); window.count = s => document.querySelectorAll(s).length; void 0");
  await layout();
  await checkAnalysis();
  await checkSuggestions();
  assert.equal(await run("count('#category option')"), 8);
  await run("by('#category').value='감정'; by('#category').dispatchEvent(new Event('change'))");
  assert.equal(await run("count('.catalog-item[data-test-id=today_cards]')"), 1);
  assert.ok(await run("[...document.querySelectorAll('.catalog-item small')].every(n => n.textContent.startsWith('감정'))"));
  await run("by('#category').value='연애'; by('#category').dispatchEvent(new Event('change'))");
  assert.ok(await run("by('#test-list .hint') !== null || [...document.querySelectorAll('.catalog-item small')].every(n => n.textContent.startsWith('연애'))"));
  await click("#new-chat");
  await click("#starters button");
  await wait("count('.assistant') === 2");
  await type("첫 줄");
  await enter(true);
  await run("by('#message').dispatchEvent(new KeyboardEvent('keydown', {key:'Enter', isComposing:true}))");
  assert.equal(await run("by('#message').value"), "첫 줄\n");
  await enter();
  await wait("count('.assistant') === 3");
  await run("window.savedFetch = window.fetch; window.fetch = () => Promise.reject(Error('offline'))");
  await type("복원");
  await click("#send");
  await wait("by('#status').textContent.includes('전송하지')");
  assert.equal(await run("by('#message').value"), "복원");
  await run("window.fetch = window.savedFetch");
  await click("#send");
  await wait("count('.assistant') === 4");
  await click("#new-chat");
  console.log("PASS 목록, 일반 대화, 전송, Enter, Shift+Enter, 한글 조합, 오류 복구");

  await click(".preview");
  await click(".intro .actions button");
  assert.equal(await run("count('.intro')"), 0);
  await click(".catalog-item[data-test-id=free_hour]");
  await click(".intro .primary");
  await click(".catalog-item[data-test-id=rest_habits]");
  assert.equal(await run("count('.question') + count('.intro')"), 1);
  await type("산책 아니면 휴식");
  await enter();
  await wait("by('#status').textContent.includes('다시')");
  assert.equal(await run("count('.user')"), 0);
  await type("저는 산책을 선택할게요");
  await enter();
  await wait("count('.result') === 1");
  assert.equal(await run("by('.result h2').textContent"), "산책으로 채우는 시간");
  await layout();
  await type("후속 대화");
  await enter();
  await wait("by('#messages').lastChild.textContent.includes('개발 모드')");
  await click(".retry");
  await click(".intro .primary");
  await run("const first = by('.option'); first.click(); first.click()");
  await wait("count('.result') === 2");
  assert.equal(await run("by('#completed-count').textContent"), "1개");
  await click(".related");
  await click(".intro .primary");
  await wait("[...document.querySelectorAll('.option img')].every(i=>i.naturalWidth>0)");
  assert.equal(await run("count('.option img')"), 3);
  await run("by('.option img').dispatchEvent(new Event('error'))");
  assert.equal(await run("count('.option .fallback')"), 1);
  await click(".option:nth-child(2)");
  await wait("count('.result') === 3");
  assert.equal(await run("by('#completed-count').textContent"), "2개");
  console.log("PASS 단일 선택, 애매한 입력, 재검사, 중복 클릭, 관련 테스트, 그림과 대체 표시");

  await click("#new-chat");
  await click(".catalog-item[data-test-id=rest_habits]");
  await click(".intro .primary");
  await click(".option:nth-child(3)");
  await wait("by('progress')?.value === 2");
  assert.equal(await run("count('.inspect')"), 0);
  await click(".back");
  assert.equal(await run("by('.option:nth-child(3)').ariaPressed"), "true");
  await type("1번");
  await enter();
  await wait("by('progress')?.value === 2");
  await run("window.fetch = () => Promise.reject(Error('offline'))");
  await click(".option");
  await wait("by('#status').textContent.includes('전송하지')");
  assert.equal(await run("by('progress').value"), 2);
  await run("window.fetch = window.savedFetch");
  await click(".pause");
  await type("잠시 쉬어 볼까요");
  await click("#send");
  await wait("!by('#resume').disabled");
  await click("#resume");
  assert.equal(await run("by('progress').value"), 2);
  await click(".option:nth-child(2)");
  await wait("by('progress')?.value === 3");
  await run("const last = by('.option:nth-child(4)'); last.click(); last.click()");
  await wait("count('.result') === 1");
  assert.match(await run("by('.result .eyebrow').textContent"), /합계 4점/);
  assert.equal(await run("count('.summary p')"), 3);
  await click("#new-chat");
  assert.equal(await run("by('#completed-count').textContent"), "0개");
  console.log("PASS 점수 수정, 일시 정지, 이어 하기, 중복 제출, 새 대화");

  await viewport(390, 844);
  await layout();
  await click("#all-tests");
  await click(".catalog-item[data-test-id=today_cards]");
  await click(".intro .primary");
  assert.equal(await run("by('.confirm').disabled"), true);
  await click(".option");
  await click(".option:nth-child(2)");
  await click(".pause");
  await click("#resume");
  assert.equal(await run("count('.option[aria-pressed=true]')"), 2);
  await click(".option:nth-child(3)");
  assert.equal(await run("by('.option:nth-child(4)').disabled"), true);
  await layout();
  await click(".confirm");
  await wait("count('.result h2') === 3");
  await layout();
  await click("#open-menu");
  await click(".catalog-item[data-test-id=woodland_house]");
  await click(".intro .primary");
  await type("처음 답변");
  await enter();
  await wait("by('progress')?.value === 2");
  await click(".stop");
  await click(".restart");
  await click(".intro .primary");
  assert.equal(await run("by('progress').value"), 1);
  await type("작은 집");
  await enter();
  await wait("by('progress')?.value === 2");
  await click(".back");
  assert.equal(await run("by('#message').value"), "작은 집");
  await type("<b>창문</b>");
  await click(".pause");
  await click("#resume");
  assert.equal(await run("by('#message').value"), "<b>창문</b>");
  await click("#send");
  await wait("by('progress')?.value === 2");
  await type("불빛");
  await enter();
  await wait("by('progress')?.value === 3");
  await type("문을 열어요");
  await click(".back");
  await click(".back");
  assert.equal(await run("by('#message').value"), "<b>창문</b>");
  await click("#send");
  await wait("by('progress')?.value === 2");
  assert.equal(await run("by('#message').value"), "불빛");
  await click("#send");
  await wait("by('progress')?.value === 3");
  assert.equal(await run("by('#message').value"), "문을 열어요");
  await click("#send");
  await wait("count('.result') === 2");
  assert.equal(await run("count('.summary b')"), 0);
  assert.equal(await run("by('.result:last-of-type .summary p').textContent"), "<b>창문</b>");
  await viewport(320, 640);
  await layout();
  console.log("PASS 모바일, 감정 카드 최소·최대, 중단과 재시작, 자유 응답 수정과 안전한 출력");

  await click("#mobile-new");
  await click("#open-menu");
  await click(".catalog-item[data-test-id=free_hour]");
  await click(".intro .primary");
  await run(`window.fetch = () => new Promise(resolve => {
    window.release = () => resolve({ok:true, json: () => ({display:'지연'})});
  })`);
  await click(".option");
  await click("#mobile-new");
  await run("release(); window.fetch = window.savedFetch");
  await delay(100);
  assert.equal(await run("by('#messages').childElementCount"), 0);
  await click("#open-menu");
  await click(".catalog-item[data-test-id=landscape]");
  await click(".intro .primary");
  await layout();
  await click(".pause");
  await type("오늘 날씨가 좋아요.");
  await enter();
  await wait("count('.inspect') === 1");
  await call("Page.reload");
  await wait("!window.by && document.querySelectorAll('.catalog-item').length >= 5");
  assert.equal(await run("document.querySelector('#messages').childElementCount"), 0);
  assert.equal(await run("document.querySelector('#message').value"), "");
  assert.equal(await run("document.querySelector('#analysis-history').length"), 0);
  assert.ok(await run("document.querySelector('#analysis-panel').hidden"));
  assert.deepEqual(errors, []);
  console.log("PASS 작은 화면, 이전 응답 차단, 새로고침");
}

try {
  await connect();
  await check();
} finally {
  if (client?.readyState === WebSocket.OPEN) {
    client.send(JSON.stringify({ id: ++nextId, method: "Browser.close" }));
    client.close();
  }
  await Promise.race([closed, delay(1500)]);
  if (chrome.exitCode === null) chrome.kill();
  await closed;
  // 이 실행에서 만든 임시 브라우저 프로필만 정리한다.
  assert.equal(dirname(resolve(profile)), resolve(tmpdir()));
  assert.match(basename(profile), /^mind-check-[a-zA-Z0-9]{6}$/);
  rmSync(profile, { recursive: true, force: true, maxRetries: 5 });
}
