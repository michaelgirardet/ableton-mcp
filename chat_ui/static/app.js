const messagesEl = document.getElementById("messages");
const toolLogEl = document.getElementById("tool-log");
const sessionPreviewEl = document.getElementById("session-preview");
const sessionTracksEl = document.getElementById("session-tracks");
const sessionScenesEl = document.getElementById("session-scenes");
const sessionTagsEl = document.getElementById("session-tags");
const suggestionsEl = document.getElementById("suggestions");
const statusBarEl = document.getElementById("status-bar");
const chatForm = document.getElementById("chat-form");
const promptInput = document.getElementById("prompt-input");
const sendBtn = document.getElementById("send-btn");
const busyLabel = document.getElementById("busy-label");
const clearBtn = document.getElementById("clear-btn");
const refreshSessionBtn = document.getElementById("refresh-session-btn");

/** @type {{role: string, content: string}[]} */
let conversationHistory = [];
let lastPlanKey = null;

function formatUserError(message) {
  const text = String(message || "");
  if (/Error in input stream/i.test(text)) {
    return (
      "Erreur Ollama : le flux a été interrompu (timeout, crash du modèle ou connexion instable). " +
      "Réessayez ou choisissez un modèle plus léger."
    );
  }
  if (/Impossible de joindre Ollama/i.test(text)) {
    return text;
  }
  return text;
}

function createTag(label, variant) {
  const tag = document.createElement("span");
  tag.className = `tag tag-${variant}`;
  tag.textContent = label;
  return tag;
}

function appendMessage(role, content, extraClass = "") {
  const wrapper = document.createElement("article");
  wrapper.className = `message ${role}${extraClass ? ` ${extraClass}` : ""}`;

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

function renderSessionTracks(tracksDetail) {
  sessionTracksEl.replaceChildren();
  if (!Array.isArray(tracksDetail) || tracksDetail.length === 0) {
    return;
  }

  for (const track of tracksDetail.slice(0, 8)) {
    const card = document.createElement("div");
    card.className = "session-track";

    const title = document.createElement("div");
    title.className = "session-track-name";
    title.textContent = `[${track.index}] ${track.name}`;
    card.append(title);

    const devices = track.devices || [];
    if (devices.length > 0) {
      const list = document.createElement("ul");
      list.className = "session-device-list";
      for (const device of devices.slice(0, 5)) {
        const item = document.createElement("li");
        item.textContent = device.name || device.class_name || "Device";
        if (device.hint) {
          const hint = document.createElement("span");
          hint.className = "session-device-hint";
          hint.textContent = ` · ${device.hint}`;
          item.append(hint);
        }
        list.append(item);
      }
      card.append(list);
    } else {
      const empty = document.createElement("p");
      empty.textContent = "Aucun device";
      card.append(empty);
    }

    sessionTracksEl.append(card);
  }
}

function renderSessionScenes(scenesData) {
  sessionScenesEl.replaceChildren();
  if (!scenesData || !Array.isArray(scenesData.scenes)) {
    return;
  }
  for (const scene of scenesData.scenes.slice(0, 6)) {
    const row = document.createElement("div");
    row.className = "session-scene";
    const clipCount = Array.isArray(scene.track_clips)
      ? scene.track_clips.filter((track) => track.has_clip).length
      : 0;
    row.textContent = `[${scene.index}] ${scene.name || "Scene"} — ${clipCount} clip(s)`;
    sessionScenesEl.append(row);
  }
}

function formatSessionSummary(session) {
  const lines = [
    `Tempo: ${session.tempo} BPM`,
    `Signature: ${session.signature_numerator}/${session.signature_denominator}`,
    `Lecture: ${session.is_playing ? "oui" : "non"}`,
  ];
  return lines.join("\n");
}

function renderSuggestions(suggestions) {
  suggestionsEl.replaceChildren();
  if (!Array.isArray(suggestions) || suggestions.length === 0) {
    return;
  }

  for (const item of suggestions) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "suggestion-chip";
    button.textContent = item.label;
    button.title = item.prompt;
    button.addEventListener("click", () => {
      promptInput.value = item.prompt;
      promptInput.focus();
    });
    suggestionsEl.append(button);
  }
}

async function loadSuggestions() {
  try {
    const response = await fetch("/api/suggestions");
    if (!response.ok) {
      return;
    }
    const data = await response.json();
    renderSuggestions(data.suggestions);
  } catch (_error) {
    // Suggestions are optional UI sugar.
  }
}

async function loadSession() {
  sessionPreviewEl.textContent = "Chargement…";
  sessionTagsEl.replaceChildren();
  sessionTracksEl.replaceChildren();
  sessionScenesEl.replaceChildren();
  try {
    const response = await fetch("/api/session");
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Session indisponible");
    }
    const session = await response.json();
    renderSessionTags(session);
    renderSessionTracks(session.tracks_detail);
    renderSessionScenes(session.scenes);
    sessionPreviewEl.textContent = formatSessionSummary(session);
    await loadSuggestions();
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
  if (type === "plan") {
    const key = JSON.stringify(data.plan ?? data.markdown ?? "");
    if (key === lastPlanKey) {
      return;
    }
    lastPlanKey = key;
    appendMessage("assistant", data.markdown || JSON.stringify(data.plan, null, 2), "plan-message");
    return;
  }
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
    appendMessage("assistant", `Erreur: ${formatUserError(error.message || error)}`);
  } finally {
    setBusy(false);
    promptInput.focus();
  }
});

clearBtn.addEventListener("click", () => {
  conversationHistory = [];
  lastPlanKey = null;
  messagesEl.innerHTML = "";
  toolLogEl.innerHTML = "";
});

refreshSessionBtn.addEventListener("click", () => {
  loadSession();
  loadStatus();
});

loadStatus();
loadSession();
