// Configure this to your deployed backend URL before going live.
const API_BASE = "http://localhost:8000";

const sessionId = (() => {
  let id = sessionStorage.getItem("rdc_session_id");
  if (!id) {
    id = "sess_" + Math.random().toString(36).slice(2) + Date.now();
    sessionStorage.setItem("rdc_session_id", id);
  }
  return id;
})();

const el = (id) => document.getElementById(id);
const messagesEl = el("rdc-chat-messages");
const bodyEl = el("rdc-chat-body");

function timeNow() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function scrollToBottom() {
  bodyEl.scrollTop = bodyEl.scrollHeight;
}

function addMessage(text, sender, sources = [], isSafety = false) {
  const row = document.createElement("div");
  row.className = `rdc-msg-row ${sender}`;

  const msg = document.createElement("div");
  msg.className = `rdc-msg ${sender}${isSafety ? " safety" : ""}`;
  msg.textContent = text;

  if (sources && sources.length > 0) {
    const src = document.createElement("div");
    src.className = "rdc-sources";
    src.innerHTML =
      "<b>Sources:</b> " +
      sources.map((s) => `${s.source_file}`).join(", ");
    msg.appendChild(src);
  }

  const stamp = document.createElement("div");
  stamp.className = "rdc-timestamp";
  stamp.textContent = timeNow();

  row.appendChild(msg);
  row.appendChild(stamp);
  messagesEl.appendChild(row);
  scrollToBottom();
}

async function sendMessage(text) {
  if (!text.trim()) return;
  addMessage(text, "user");
  el("rdc-chat-input").value = "";

  try {
    const res = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: text }),
    });

    if (!res.ok) {
      addMessage("Sorry, something went wrong. Please try again.", "bot", [], true);
      return;
    }

    const data = await res.json();
    addMessage(data.reply, "bot", data.sources, data.is_safety_override);
  } catch (err) {
    addMessage(
      "I'm having trouble connecting right now. Please try again shortly.",
      "bot",
      [],
      true
    );
  }
}

function showWelcome() {
  const row = document.createElement("div");
  row.className = "rdc-msg-row bot";
  const msg = document.createElement("div");
  msg.className = "rdc-msg bot welcome";
  msg.innerHTML =
    '<span class="rdc-welcome-icon">✦</span>Welcome!' +
    "<strong>I'm Rashid Dental AI Assistant.</strong>" +
    "How can I help you today?";
  const stamp = document.createElement("div");
  stamp.className = "rdc-timestamp";
  stamp.textContent = timeNow();
  row.appendChild(msg);
  row.appendChild(stamp);
  messagesEl.appendChild(row);
}

function openChat() {
  el("rdc-chat-panel").classList.remove("rdc-hidden");
  if (!messagesEl.hasChildNodes()) {
    showWelcome();
  }
  scrollToBottom();
}

// ===== Landing page feature cards -> open chat =====
document.querySelectorAll(".rdc-feature-card").forEach((card) => {
  card.onclick = () => {
    openChat();
    const action = card.dataset.action;
    if (action === "book") {
      el("rdc-appointment-panel").classList.remove("rdc-hidden");
      el("rdc-quick-actions").classList.add("rdc-hidden");
    }
  };
});

// ===== Toggle open/close/minimize =====
el("rdc-chat-toggle").onclick = openChat;
el("rdc-chat-close").onclick = () => el("rdc-chat-panel").classList.add("rdc-hidden");
el("rdc-chat-minimize").onclick = () => el("rdc-chat-panel").classList.add("rdc-hidden");

el("rdc-scroll-bottom").onclick = scrollToBottom;

// ===== Quick action buttons =====
document.querySelectorAll(".rdc-quick-btn").forEach((btn) => {
  btn.onclick = () => {
    if (btn.dataset.action === "book") {
      el("rdc-appointment-panel").classList.remove("rdc-hidden");
      el("rdc-quick-actions").classList.add("rdc-hidden");
    } else if (btn.dataset.question) {
      sendMessage(btn.dataset.question);
      el("rdc-quick-actions").classList.add("rdc-hidden");
    }
  };
});

// ===== Chat form =====
el("rdc-chat-form").onsubmit = (e) => {
  e.preventDefault();
  sendMessage(el("rdc-chat-input").value);
  el("rdc-quick-actions").classList.add("rdc-hidden");
};

// ===== Appointment booking =====
el("rdc-apt-cancel").onclick = () => {
  el("rdc-appointment-panel").classList.add("rdc-hidden");
  el("rdc-quick-actions").classList.remove("rdc-hidden");
};

el("rdc-apt-submit").onclick = async () => {
  const payload = {
    session_id: sessionId,
    patient_name: el("rdc-apt-name").value.trim(),
    phone_number: el("rdc-apt-phone").value.trim(),
    service_requested: el("rdc-apt-service").value.trim(),
    preferred_date: el("rdc-apt-date").value.trim(),
    preferred_time: el("rdc-apt-time").value.trim() || null,
  };

  if (!payload.patient_name || !payload.phone_number || !payload.service_requested || !payload.preferred_date) {
    addMessage("Please fill in name, phone, service, and preferred date.", "bot", [], true);
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/api/appointments`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (!res.ok) {
      addMessage("Couldn't submit the request — please check the details and try again.", "bot", [], true);
      return;
    }

    addMessage(data.message, "bot");
    el("rdc-appointment-panel").classList.add("rdc-hidden");
    ["rdc-apt-name", "rdc-apt-phone", "rdc-apt-service", "rdc-apt-date", "rdc-apt-time"].forEach(
      (id) => (el(id).value = "")
    );
  } catch (err) {
    addMessage("Couldn't reach the server. Please try again shortly.", "bot", [], true);
  }
};
