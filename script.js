/* ─────────────────────────────────────────────────────────────────────────────
   PathBot — AI Career Advisor  |  script.js
───────────────────────────────────────────────────────────────────────────── */

// ── DOM references ────────────────────────────────────────────────────────────
const chatWindow = document.getElementById("chatWindow");
const userInput  = document.getElementById("userInput");
const sendBtn    = document.getElementById("sendBtn");
const resetBtn   = document.getElementById("resetBtn");
const chipsRow   = document.getElementById("chipsRow");

// ── Session ID (tab-scoped, keeps Flask state consistent) ─────────────────────
const SESSION_ID = "sess_" + Math.random().toString(36).slice(2, 10);

// ── Typing animation delay (ms per character, for realistic effect) ───────────
const TYPING_DELAY_BASE = 600;   // min ms before first character
const TYPING_SPEED      = 18;    // ms per character (approx)

// ── Initialise ────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  fetchInit();
  userInput.addEventListener("keydown", onKeyDown);
  sendBtn.addEventListener("click", onSend);
  resetBtn.addEventListener("click", onReset);
  bindChips();
});

// ── Fetch opening message from Flask ─────────────────────────────────────────
async function fetchInit() {
  setInputLocked(true);
  showTyping();
  try {
    const res  = await fetch("/init");
    const data = await res.json();
    removeTyping();
    await appendBotMessage(data.reply);
  } catch (err) {
    removeTyping();
    appendBotMessage("⚠️ Could not connect to the server. Please refresh the page.");
  } finally {
    setInputLocked(false);
    userInput.focus();
  }
}

// ── Send user message ─────────────────────────────────────────────────────────
async function onSend() {
  const text = userInput.value.trim();
  if (!text) return;

  userInput.value = "";
  appendUserMessage(text);
  hideChips();
  setInputLocked(true);

  showTyping();

  try {
    const res  = await fetch("/chat", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ session_id: SESSION_ID, message: text }),
    });

    if (!res.ok) throw new Error("Network response was not ok");

    const data = await res.json();
    removeTyping();

    // Delay typing animation proportional to reply length
    const delay = Math.min(TYPING_DELAY_BASE + data.reply.length * TYPING_SPEED, 2800);
    await sleep(delay);
    await appendBotMessage(data.reply);

  } catch (err) {
    removeTyping();
    appendBotMessage("⚠️ Something went wrong. Please try again.");
  } finally {
    setInputLocked(false);
    userInput.focus();
  }
}

// ── Reset chat ────────────────────────────────────────────────────────────────
async function onReset() {
  chatWindow.innerHTML = "";
  showChips();
  setInputLocked(true);
  showTyping();

  try {
    const res  = await fetch("/chat", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ session_id: SESSION_ID, message: "reset" }),
    });
    const data = await res.json();
    removeTyping();
    await appendBotMessage(data.reply);
  } catch {
    removeTyping();
    appendBotMessage("⚠️ Reset failed. Please refresh the page.");
  } finally {
    setInputLocked(false);
    userInput.focus();
  }
}

// ── Enter key handler ─────────────────────────────────────────────────────────
function onKeyDown(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    onSend();
  }
}

// ── Chip click handler ────────────────────────────────────────────────────────
function bindChips() {
  chipsRow.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      userInput.value = chip.dataset.msg;
      onSend();
    });
  });
}

// ── Append a user message bubble ─────────────────────────────────────────────
function appendUserMessage(text) {
  const wrapper = createMessageWrapper("user");
  const avatar  = createAvatar("user");
  const bubble  = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubble);
  chatWindow.appendChild(wrapper);
  scrollToBottom();
}

// ── Append a bot message bubble (with simulated typewriter for short msgs) ────
async function appendBotMessage(html) {
  const wrapper = createMessageWrapper("bot");
  const avatar  = createAvatar("bot");
  const bubble  = document.createElement("div");
  bubble.className = "bubble";

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubble);
  chatWindow.appendChild(wrapper);
  scrollToBottom();

  // For long/HTML content just inject directly; typewriter only for short plain text
  if (html.length < 140 && !html.includes("<div") && !html.includes("<ul")) {
    await typewriterInsert(bubble, html);
  } else {
    bubble.innerHTML = html;
    scrollToBottom();
  }
}

// ── Typewriter character insertion ───────────────────────────────────────────
async function typewriterInsert(el, html) {
  const stripped = html.replace(/<[^>]+>/g, "");
  const words = stripped.split(" ");
  el.innerHTML = "";

  for (let i = 0; i < words.length; i++) {
    el.innerHTML += (i === 0 ? "" : " ") + words[i];
    scrollToBottom();
    await sleep(38 + Math.random() * 22);
  }

  // Replace with real HTML once typewriter finishes (for links etc.)
  el.innerHTML = html;
  scrollToBottom();
}

// ── Typing indicator ──────────────────────────────────────────────────────────
function showTyping() {
  const indicator = document.createElement("div");
  indicator.className = "typing-indicator";
  indicator.id = "typingIndicator";

  const avatar = createAvatar("bot");
  const dots   = document.createElement("div");
  dots.className = "typing-dots";
  dots.innerHTML = "<span></span><span></span><span></span>";

  indicator.appendChild(avatar);
  indicator.appendChild(dots);
  chatWindow.appendChild(indicator);
  scrollToBottom();
}

function removeTyping() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function createMessageWrapper(role) {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  return div;
}

function createAvatar(role) {
  const div = document.createElement("div");
  div.className = "msg-avatar";
  div.textContent = role === "bot" ? "🤖" : "🧑";
  return div;
}

function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function setInputLocked(locked) {
  userInput.disabled = locked;
  sendBtn.disabled   = locked;
}

function hideChips() {
  chipsRow.classList.add("hidden");
}

function showChips() {
  chipsRow.classList.remove("hidden");
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}
