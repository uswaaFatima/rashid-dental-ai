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
const suggestedEl = el("rdc-suggested-questions");

function addMessage(text, sender, sources = [], isSafety = false) {
  const msg = document.createElement("div");
  msg.className = `rdc-msg ${sender}${isSafety ? " safety" : ""}`;
  msg.textContent = text;

  if (sources && sources.length > 0) {
    const src = document.createElement("div");
    src.className = "rdc-sources";
    src.textContent =
      "Source: " + sources.map((s) => `${s.source_file} — ${s.heading}`).join("; ");
    msg.appendChild(src);
  }

  messagesEl.appendChild(msg);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function renderSuggestions(questions) {
  suggestedEl.innerHTML = "";
  (questions || []).forEach((q) => {
    const chip = document.createElement("button");
    chip.className = "rdc-chip";
    chip.textContent = q;
    chip.onclick = () => sendMessage(q);
    suggestedEl.appendChild(chip);
  });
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
    renderSuggestions(data.suggested_questions);
  } catch (err) {
    addMessage(
      "I'm having trouble connecting right now. Please try again shortly.",
      "bot",
      [],
      true
    );
  }
}

// ===== Toggle open/close =====
el("rdc-chat-toggle").onclick = () => {
  el("rdc-chat-panel").classList.remove("rdc-hidden");
  if (!messagesEl.hasChildNodes()) {
    addMessage(
      "Hi! I'm the AI assistant for Rashid Dental Clinic. I can help with " +
        "services, hours, location, and booking appointments. How can I help?",
      "bot"
    );
    renderSuggestions([
      "What services do you offer?",
      "What are your opening hours?",
      "How do I book an appointment?",
    ]);
  }
};
el("rdc-chat-close").onclick = () => el("rdc-chat-panel").classList.add("rdc-hidden");

// ===== Chat form =====
el("rdc-chat-form").onsubmit = (e) => {
  e.preventDefault();
  sendMessage(el("rdc-chat-input").value);
};

// ===== Appointment booking =====
el("rdc-book-btn").onclick = () => {
  el("rdc-appointment-panel").classList.remove("rdc-hidden");
};
el("rdc-apt-cancel").onclick = () => {
  el("rdc-appointment-panel").classList.add("rdc-hidden");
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
