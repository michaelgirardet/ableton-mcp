const messagesEl = document.getElementById("messages");
const toolLogEl = document.getElementById("tool-log");
const sessionPreviewEl = document.getElementById("session-preview");
const sessionTagsEl = document.getElementById("session-tags");
const statusBarEl = document.getElementById("status-bar");
const chatForm = document.getElementById("chat-form");
const promptInput = document.getElementById("prompt-input");
const sendBtn = document.getElementById("send-btn");
const busyLabel = document.getElementById("busy-label");
const clearBtn = document.getElementById("clear-btn");
const refreshSessionBtn = document.getElementById("refresh-session-btn");

/** @type {{role: string, content: string}[]} */
let conversationHistory = [];

function createTag(label, variant) {
  const tag = document.createElement("span");
  tag.className = `tag tag-${variant}`;
  tag.textContent = label;
  return tag;
}

function appendMessage(role, content) {
  const wrapper = document.createElement("article");
  wrapper.className = `message ${role}`;

  const meta = document.createElement("div");
  meta.className = "message-meta";
  meta.append(
    createTag(role === "user" ? "Vous" : "Assistant", role === "user" ? "coral" : "teal")
  );

  const body = document.createElement("p");
  body.className = "message-body";
  body.textContent = content;

  wrapper.append(meta, body);
  messagesEl.appendChild(wrapper);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function appendToolLog(name, preview, isError = false) {
  const item = document.createElement("li");
  item.className = `tool-entry${isError ? " error" : ""}`;

  item.append(createTag(name, isError ? "coral" : "teal"));

  const previewEl = document.createElement("p");
  previewEl.className = "tool-preview";
  previewEl.textContent = preview;

  item.append(previewEl);
  toolLogEl.prepend(item);
}

function setBusy(isBusy) {
  sendBtn.disabled = isBusy;
  promptInput.disabled = isBusy;
  busyLabel.hidden = !isBusy;
}

async function loadStatus() {
  const response = await fetch("/api/status");
  const data = await response.json();
  const connected = data.mcp_connected ? "MCP connecté" : "MCP déconnecté";
  statusBarEl.textContent = `${connected} · ${data.model}`;
  statusBarEl.className = data.mcp_connected ? "status ok" : "status error";
}

function renderSessionTags(session) {
  sessionTagsEl.replaceChildren(
    createTag(`${session.tempo} BPM`, "teal"),
    createTag(
      `${session.signature_numerator}/${session.signature_denominator}`,
      "coral"
    ),
    createTag(`${session.track_count} pistes`, "teal"),
    createTag(session.is_playing ? "Lecture" : "Stop", "coral")
  );
}

function formatSessionSummary(session) {
  const lines = [];

  if (Array.isArray(session.tracks) && session.tracks.length > 0) {
    lines.push("Pistes:");
    for (const track of session.tracks.slice(0, 10)) {
      lines.push(`[${track.index}] ${track.name}`);
    }
  } else {
    lines.push("Aucune piste détectée.");
  }

  return lines.join("\n");
}

async function loadSession() {
  sessionPreviewEl.textContent = "Chargement…";
  sessionTagsEl.replaceChildren();
  try {
    const response = await fetch("/api/session");
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Session indisponible");
    }
    const session = await response.json();
    renderSessionTags(session);
    sessionPreviewEl.textContent = formatSessionSummary(session);
  } catch (error) {
    sessionPreviewEl.textContent = String(error.message || error);
  }
}

async function streamChat(message) {
  const response = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      history: conversationHistory,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Erreur chat");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let finalAnswer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) {
      break;
    }
    buffer += decoder.decode(value, { stream: true });

    let boundary = buffer.indexOf("\n\n");
    while (boundary !== -1) {
      const chunk = buffer.slice(0, boundary);
      buffer = buffer.slice(boundary + 2);
      if (chunk.startsWith("data: ")) {
        const payload = JSON.parse(chunk.slice(6));
        handleStreamEvent(payload);
        if (payload.type === "done") {
          finalAnswer = payload.data.answer;
        }
        if (payload.type === "error") {
          throw new Error(payload.data.message);
        }
      }
      boundary = buffer.indexOf("\n\n");
    }
  }

  return finalAnswer;
}

function handleStreamEvent(payload) {
  const { type, data } = payload;
  if (type === "tool_call") {
    appendToolLog(
      data.name,
      JSON.stringify(data.arguments ?? {}, null, 0).slice(0, 240)
    );
    return;
  }
  if (type === "tool_result") {
    appendToolLog(data.name, data.preview || data.result || "", Boolean(data.error));
    return;
  }
  if (type === "done") {
    loadSession();
  }
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = promptInput.value.trim();
  if (!message) {
    return;
  }

  appendMessage("user", message);
  conversationHistory.push({ role: "user", content: message });
  promptInput.value = "";
  setBusy(true);

  try {
    const answer = await streamChat(message);
    appendMessage("assistant", answer);
    conversationHistory.push({ role: "assistant", content: answer });
  } catch (error) {
    appendMessage("assistant", `Erreur: ${error.message || error}`);
  } finally {
    setBusy(false);
    promptInput.focus();
  }
});

clearBtn.addEventListener("click", () => {
  conversationHistory = [];
  messagesEl.innerHTML = "";
  toolLogEl.innerHTML = "";
});

refreshSessionBtn.addEventListener("click", () => {
  loadSession();
  loadStatus();
});

loadStatus();
loadSession();
