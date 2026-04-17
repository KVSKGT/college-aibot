/* ═══════════════════════════════════════════════════════════════
   VNR VJIET AI Assistant — Chat Logic
   ═══════════════════════════════════════════════════════════════ */

const API_URL = window.location.origin;
let conversationHistory = [];
let activeCategory = "";
let currentSources = [];

// ── DOM Elements ───────────────────────────────────────────────
const chatMessages   = document.getElementById("chatMessages");
const chatInput      = document.getElementById("chatInput");
const sendBtn        = document.getElementById("sendBtn");
const voiceBtn       = document.getElementById("voiceBtn");
const welcomeScreen  = document.getElementById("welcomeScreen");
const newChatBtn     = document.getElementById("newChatBtn");
const categoryChips  = document.getElementById("categoryChips");
const historyList    = document.getElementById("historyList");
const sourcesModal   = document.getElementById("sourcesModal");
const sourcesBody    = document.getElementById("sourcesBody");
const modalClose     = document.getElementById("modalClose");
const menuToggle     = document.getElementById("menuToggle");
const sidebar        = document.getElementById("sidebar");

// ── Input Handling ─────────────────────────────────────────────
chatInput.addEventListener("input", () => {
    sendBtn.classList.toggle("active", chatInput.value.trim().length > 0);
    // Auto-resize
    chatInput.style.height = "auto";
    chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + "px";
});

chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        if (chatInput.value.trim()) sendMessage();
    }
});

sendBtn.addEventListener("click", () => {
    if (chatInput.value.trim()) sendMessage();
});

// ── Suggestion Cards ───────────────────────────────────────────
document.querySelectorAll(".suggestion-card").forEach((card) => {
    card.addEventListener("click", () => {
        chatInput.value = card.dataset.query;
        sendBtn.classList.add("active");
        sendMessage();
    });
});

// ── Category Filter ────────────────────────────────────────────
categoryChips.addEventListener("click", (e) => {
    const chip = e.target.closest(".chip");
    if (!chip) return;

    categoryChips.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
    chip.classList.add("active");
    activeCategory = chip.dataset.category || "";
});

// ── New Chat ───────────────────────────────────────────────────
newChatBtn.addEventListener("click", () => {
    conversationHistory = [];
    chatMessages.innerHTML = "";
    chatMessages.appendChild(welcomeScreen);
    welcomeScreen.style.display = "flex";
    chatInput.value = "";
    sendBtn.classList.remove("active");
    currentSources = [];
});

// ── Mobile Menu ────────────────────────────────────────────────
menuToggle.addEventListener("click", () => sidebar.classList.toggle("open"));
document.addEventListener("click", (e) => {
    if (sidebar.classList.contains("open") && !sidebar.contains(e.target) && e.target !== menuToggle) {
        sidebar.classList.remove("open");
    }
});

// ── Sources Modal ──────────────────────────────────────────────
modalClose.addEventListener("click", () => sourcesModal.classList.remove("show"));
sourcesModal.addEventListener("click", (e) => {
    if (e.target === sourcesModal) sourcesModal.classList.remove("show");
});

function showSources(sources) {
    sourcesBody.innerHTML = sources.map((s, i) => `
        <div class="source-card">
            <div class="source-header">
                <span class="source-tag">${escapeHtml(s.category || "general")}</span>
                <span class="source-score">Score: ${(s.score * 100).toFixed(1)}%</span>
            </div>
            <div class="source-text">${escapeHtml(s.chunk_text)}</div>
            ${s.source ? `<div class="source-origin">Source: ${escapeHtml(s.source)}</div>` : ""}
        </div>
    `).join("");
    sourcesModal.classList.add("show");
}

// ── Send Message ───────────────────────────────────────────────
async function sendMessage() {
    const question = chatInput.value.trim();
    if (!question) return;

    // Hide welcome
    welcomeScreen.style.display = "none";

    // Add user message
    appendMessage("user", question);
    conversationHistory.push({ role: "user", content: question });

    // Clear input
    chatInput.value = "";
    chatInput.style.height = "auto";
    sendBtn.classList.remove("active");

    // Show typing
    const typingEl = appendTyping();
    scrollToBottom();

    // Save to history
    saveToHistory(question);

    try {
        const response = await fetch(`${API_URL}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                question: question,
                conversation_history: conversationHistory.slice(-6),
                category_filter: activeCategory || null,
            }),
        });

        typingEl.remove();

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();
        const answer = data.answer || "I'm sorry, I couldn't generate a response.";

        appendMessage("bot", answer, data.sources || []);
        conversationHistory.push({ role: "assistant", content: answer });
        currentSources = data.sources || [];

    } catch (error) {
        typingEl.remove();
        console.error("Chat error:", error);
        appendMessage("bot", "⚠️ I'm having trouble connecting to the server. Please make sure the backend is running and try again.", []);
    }

    scrollToBottom();
}

// ── Append Message ─────────────────────────────────────────────
function appendMessage(role, content, sources = []) {
    const div = document.createElement("div");
    div.className = `message ${role}`;

    const avatarText = role === "user" ? "U" : "AI";
    const formattedContent = role === "bot" ? formatMarkdown(content) : escapeHtml(content);

    let actionsHtml = "";
    if (role === "bot" && sources.length > 0) {
        actionsHtml = `
            <div class="msg-actions">
                <button class="sources-btn" onclick="showSources(${escapeAttr(JSON.stringify(sources))})">
                    📄 ${sources.length} sources
                </button>
            </div>
        `;
    }

    div.innerHTML = `
        <div class="msg-avatar">${avatarText}</div>
        <div class="msg-body">
            <div class="msg-bubble">${formattedContent}</div>
            ${actionsHtml}
        </div>
    `;

    chatMessages.appendChild(div);

    // Attach source handlers with closure
    if (role === "bot" && sources.length > 0) {
        const btn = div.querySelector(".sources-btn");
        if (btn) {
            btn.onclick = () => showSources(sources);
        }
    }
}

function appendTyping() {
    const div = document.createElement("div");
    div.className = "message bot";
    div.innerHTML = `
        <div class="msg-avatar">AI</div>
        <div class="msg-body">
            <div class="msg-bubble typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    chatMessages.appendChild(div);
    return div;
}

// ── Formatting ─────────────────────────────────────────────────
function formatMarkdown(text) {
    // Basic markdown → HTML
    let html = escapeHtml(text);

    // Bold: **text**
    html = html.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");

    // Bullet lists: lines starting with - or *
    html = html.replace(/^[\-\*]\s+(.+)$/gm, "<li>$1</li>");
    html = html.replace(/(<li>.*<\/li>\n?)+/g, "<ul>$&</ul>");

    // Numbered lists: lines starting with 1. 2. etc
    html = html.replace(/^\d+\.\s+(.+)$/gm, "<li>$1</li>");

    // Inline code
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");

    // Paragraphs
    html = html.replace(/\n\n/g, "</p><p>");
    html = html.replace(/\n/g, "<br>");
    html = `<p>${html}</p>`;

    // Clean up empty paragraphs
    html = html.replace(/<p>\s*<\/p>/g, "");

    return html;
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function escapeAttr(text) {
    return text.replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

// ── Scrolling ──────────────────────────────────────────────────
function scrollToBottom() {
    requestAnimationFrame(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });
}

// ── History ────────────────────────────────────────────────────
function saveToHistory(question) {
    const stored = JSON.parse(localStorage.getItem("vnr_chat_history") || "[]");
    stored.unshift({ text: question, time: Date.now() });
    // Keep last 20
    if (stored.length > 20) stored.length = 20;
    localStorage.setItem("vnr_chat_history", JSON.stringify(stored));
    renderHistory();
}

function renderHistory() {
    const stored = JSON.parse(localStorage.getItem("vnr_chat_history") || "[]");
    if (stored.length === 0) {
        historyList.innerHTML = '<div class="history-empty">No conversations yet</div>';
        return;
    }
    historyList.innerHTML = stored.map(item => {
        const text = item.text.length > 35 ? item.text.slice(0, 35) + "…" : item.text;
        return `<div class="history-item" title="${escapeAttr(item.text)}">${escapeHtml(text)}</div>`;
    }).join("");

    historyList.querySelectorAll(".history-item").forEach((el, i) => {
        el.addEventListener("click", () => {
            chatInput.value = stored[i].text;
            sendBtn.classList.add("active");
            sidebar.classList.remove("open");
        });
    });
}

// ── Voice Input (Web Speech API) ───────────────────────────────
let recognition = null;
let isRecording = false;

if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = "en-IN";

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        chatInput.value = transcript;
        sendBtn.classList.add("active");
        stopRecording();
    };

    recognition.onerror = () => stopRecording();
    recognition.onend = () => stopRecording();
} else {
    voiceBtn.style.display = "none";
}

voiceBtn.addEventListener("click", () => {
    if (!recognition) return;
    if (isRecording) {
        recognition.stop();
        stopRecording();
    } else {
        recognition.start();
        isRecording = true;
        voiceBtn.classList.add("recording");
    }
});

function stopRecording() {
    isRecording = false;
    voiceBtn.classList.remove("recording");
}

// ── Init ───────────────────────────────────────────────────────
renderHistory();
