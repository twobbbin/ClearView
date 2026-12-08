const form = document.getElementById("chat-form");
const input = document.getElementById("user-input");
const chatBody = document.getElementById("chat-body");
const submitButton = form.querySelector("button[type='submit']");

const chatHistory = [];
let activeAnalysis = null;
let isSubmitting = false;

function loadLatestAnalysis() {
  try {
    const raw = sessionStorage.getItem("clearview_latest_analysis");
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (!parsed || !Array.isArray(parsed.top_classes) || parsed.top_classes.length === 0) {
      return null;
    }
    return parsed;
  } catch (err) {
    console.warn("분석 결과 불러오기 실패:", err);
    return null;
  }
}

function initFollowUpMessage() {
  const params = new URLSearchParams(window.location.search);
  const entrySource = params.get("from");
  const storedAnalysis = loadLatestAnalysis();

  if (entrySource !== "main" && storedAnalysis) {
    activeAnalysis = storedAnalysis;
    const topClass = storedAnalysis.top_classes[0].class;
    const summary = storedAnalysis.top_classes
      .map(item => `${item.class} (${(item.confidence * 100).toFixed(2)}%)`)
      .join(", ");

    const followUp = topClass === "정상"
      ? `이미지 분석 결과는 ${summary}으로 확인되었어요.\n평소 피부 관리 방법이나 추가로 걱정되는 증상이 있다면 편하게 질문해 주세요.`
      : `이미지 분석 결과로 ${summary} 소견이 확인되었어요.\n${topClass}의 일반적인 증상, 원인, 관리 방법 등 궁금한 점을 편하게 질문해 주세요.`;

    appendMessage("bot", followUp);
    return;
  }

  activeAnalysis = null;
  appendMessage(
    "bot",
    "요즘 걱정되는 피부 증상이나 궁금한 피부질환이 있으신가요? 증상이나 평소 관리 방법 등 궁금한 내용을 편하게 물어봐 주세요."
  );
}

initFollowUpMessage();

form.addEventListener("submit", async function (e) {
  e.preventDefault();
  if (isSubmitting) return;

  const userMessage = input.value.trim();
  if (userMessage === "") return;

  isSubmitting = true;
  if (submitButton) submitButton.disabled = true;

  appendMessage("user", userMessage);
  input.value = "";

  const pendingMsg = appendMessage("bot", "답변을 생성 중입니다...");

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: userMessage,
        history: chatHistory.slice(-12),
        analysis_context: activeAnalysis
      })
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      pendingMsg.textContent = data.detail || "챗봇 응답 생성에 실패했습니다.";
      return;
    }

    const reply = data.reply || "챗봇 응답 없음";
    pendingMsg.textContent = reply;
    chatHistory.push({ role: "user", text: userMessage });
    chatHistory.push({ role: "model", text: reply });
    scrollToBottom();
  } catch (err) {
    pendingMsg.textContent = "서버 연결 실패 😢";
  } finally {
    isSubmitting = false;
    if (submitButton) submitButton.disabled = false;
  }
});

function appendMessage(type, text) {
  const msg = document.createElement("div");
  msg.className = `message ${type}`;
  msg.style.whiteSpace = "pre-wrap";
  msg.textContent = text;
  chatBody.appendChild(msg);
  scrollToBottom();
  return msg;
}

function scrollToBottom() {
  chatBody.scrollTop = chatBody.scrollHeight;
}
